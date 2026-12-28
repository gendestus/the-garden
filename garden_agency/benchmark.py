"""Debian M1 engineering fixture. No evolutionary updates or gate evaluation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import statistics
import subprocess
import sys
import time
import multiprocessing as mp

import numpy as np
from .batch import Batch, initial, draws
from .reference import Reference
from .verify import verify, restart


def digest(state, counters):
    # Per-world hashes compose in the same order for split and unsplit batches.
    fields = sorted({**state,**counters}.items())
    hashes = []
    for i in range(len(state['pos'])):
        h = hashlib.sha256()
        for key,value in fields:
            h.update(key.encode())
            h.update(value[i].tobytes())
        hashes.append(h.digest())
    return b''.join(hashes)


def shard(args):
    seeds,steps = args
    batch = Batch(initial(seeds))
    for t in range(steps):
        batch.step(draws(seeds,t))
    finished = time.perf_counter()
    counters = {key:getattr(batch,key) for key in ('decisions','occupancy','births')}
    return digest(batch.s,counters),int(batch.decisions.sum()),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,finished


def parallel(pool,seeds,steps,repeats):
    parts = [seeds[i:i+len(seeds)//8] for i in range(0,len(seeds),len(seeds)//8)]
    pool.map(shard,[(p,3) for p in parts])
    samples,checks = [],set()
    for _ in range(repeats):
        start = time.perf_counter()
        result = pool.map(shard,[(p,steps) for p in parts])
        # Debian perf_counter is shared across processes. Exclude validation.
        samples.append(max(x[3] for x in result)-start)
        checks.add(hashlib.sha256(b''.join(x[0] for x in result)).hexdigest())
    if len(checks)!=1:
        raise RuntimeError('Nonrepeatable CPU pool')
    decisions = sum(x[1] for x in result)
    seconds = statistics.median(samples)
    return dict(backend='numpy-8',worlds=len(seeds),steps=steps,seconds=samples,
                median_seconds=seconds,decisions=decisions,decisions_s=decisions/seconds,
                world_ticks_s=len(seeds)*steps/seconds,checksum=checks.pop(),
                maximum_worker_peak_rss_kib=max(x[2] for x in result))


def measure(kind,seeds,steps,repeats):
    gpu = kind=='cuda'
    if gpu:
        import torch
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    def fresh():
        state = initial(seeds)
        return Reference(state) if kind=='reference' else Batch(state,kind)
    warm = fresh()
    for t in range(3):
        warm.step(draws(seeds,t))
    del warm
    samples = []
    checks = set()
    for _ in range(repeats):
        if gpu:
            torch.cuda.synchronize()
        start = time.perf_counter()
        b = fresh()
        for t in range(steps):
            b.step(draws(seeds,t))
        if gpu:
            torch.cuda.synchronize()
        samples.append(time.perf_counter()-start)
        data = b.s if kind=='reference' else b.export()
        counters = {k:b.host(getattr(b,k)) if gpu else getattr(b,k)
                    for k in ('decisions','occupancy','births')}
        checks.add(hashlib.sha256(digest(data,counters)).hexdigest())
        del b
    if len(checks)!=1:
        raise RuntimeError('Nonrepeatable workload')
    decisions = int(counters['decisions'].sum())
    seconds = statistics.median(samples)
    return dict(backend=kind,worlds=len(seeds),steps=steps,seconds=samples,
                median_seconds=seconds,decisions=decisions,decisions_s=decisions/seconds,
                world_ticks_s=len(seeds)*steps/seconds,checksum=checks.pop(),
                process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                peak_allocated_bytes=torch.cuda.max_memory_allocated() if gpu else None,
                peak_reserved_bytes=torch.cuda.max_memory_reserved() if gpu else None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cpu-only',action='store_true')
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True,exist_ok=False)
    report = dict(status='incomplete',python=platform.python_version(),numpy=np.__version__,
                  cpu=platform.processor(),cpu_count=os.cpu_count(),measurements=[],checks={})
    if Path('/proc/cpuinfo').exists():
        report['cpu'] = next((line.split(':',1)[1].strip() for line in
                              Path('/proc/cpuinfo').read_text().splitlines()
                              if line.startswith('model name')),report['cpu'])
    def flush():
        tmp = out/'report.tmp'
        tmp.write_text(json.dumps(report,indent=2)+'\n')
        tmp.replace(out/'report.json')
    print(out/'report.json',flush=True)
    try:
        report['code'] = {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          sorted(Path('garden_agency').glob('*.py'))+
                          [Path(k+'.py') for k in ('world','agency','ecology','colony')]}
        report['commit'] = subprocess.run(['git','rev-parse','HEAD'],text=True,
            capture_output=True).stdout.strip()
        devices = ['numpy']
        if not args.cpu_only:
            import torch
            report['torch'] = str(torch.__version__)
            report['cuda_build'] = torch.version.cuda
            if not torch.cuda.is_available():
                raise RuntimeError('CUDA unavailable in this Python environment')
            report['gpu'] = torch.cuda.get_device_name(0)
            report['capability'] = torch.cuda.get_device_capability(0)
            report['gpu_free_total_bytes'] = torch.cuda.mem_get_info()
            devices.append('cuda')
        for device in devices:
            report['checks'][device] = verify(device)
            restart(device)
            report['checks'][device]['restart'] = True
            flush()
        with mp.get_context('spawn').Pool(8) as pool:
            for width in (8,32,128,256):
                seeds = range(92000,92000+width)
                rows = {}
                kinds = (['reference'] if width==8 else [])+['numpy','numpy-8']+devices[1:]
                for backend in kinds:
                    row = (parallel(pool,seeds,32,3) if backend=='numpy-8'
                           else measure(backend,seeds,32,3))
                    if rows and row['checksum']!=rows[kinds[0]]['checksum']:
                        raise RuntimeError(f'{backend} failed parity at batch {width}')
                    if backend=='cuda':
                        row['speedup_over_best_cpu'] = min(
                            rows[k]['median_seconds'] for k in ('numpy','numpy-8')
                        )/row['median_seconds']
                    rows[backend] = row
                    report['measurements'].append(row)
                    print(backend,width,round(row['decisions_s']),'decisions/s',flush=True)
                    flush()
        report['status'] = 'cpu-only' if args.cpu_only else 'verified'
    except Exception as exc:
        report['status'] = 'failed'
        report['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        flush()


if __name__=='__main__':
    main()
