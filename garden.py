"""Run the CPU reference study from a clean checkout. No default training command."""
import argparse
import csv
import json
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from signaling import BATCH, EVAL, STREAMS, checks, initialize, trial, update

SEEDS = {'pilot': range(101, 105), 'confirm': range(1001, 1025)}
COLUMNS = 'update trials reward_mean sender_entropy receiver_entropy baseline seconds'.split()


def now():
    return datetime.now(timezone.utc).isoformat()


def save_json(path, data):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf8')
    temp.replace(path)


def checkpoint(folder, state):
    tmp = folder / 'saving.npz'
    np.savez(tmp, **state)
    tmp.replace(folder / f"step-{int(state['step']):04d}.npz")


def restore(path):
    with np.load(path, allow_pickle=False) as data:
        state = dict(data)
    for key in ('seed', 'step', 'baseline'):
        state[key] = state[key].item()
    return state


def integrity():
    from tempfile import TemporaryDirectory
    result = checks()
    with TemporaryDirectory() as tmp:
        state = initialize(77)
        update(state, 'intact')
        checkpoint(Path(tmp), state)
        copy = restore(Path(tmp) / 'step-0001.npz')
        for _ in range(3):
            update(state, 'intact')
            update(copy, 'intact')
        for key in state:
            np.testing.assert_array_equal(state[key], copy[key])
    return dict(result, resume='passed')


def train(folder, seed, condition, limit=1024):
    checkpoints = sorted(folder.glob('step-*.npz'))
    path = folder / 'metrics.csv'
    if checkpoints:
        state = restore(checkpoints[-1])
        if state['seed'] != seed:
            raise ValueError('Checkpoint seed mismatch')
        with path.open(newline='') as f:
            lines = list(csv.reader(f))[:state['step']+1]
        if len(lines) != state['step']+1 or lines[0] != COLUMNS:
            raise ValueError('Missing metrics at checkpoint')
    else:
        state, lines = initialize(seed), [COLUMNS]
    temp = folder / 'metrics.tmp'
    with temp.open('w', newline='') as f:
        csv.writer(f).writerows(lines)
    temp.replace(path)
    if not checkpoints:
        checkpoint(folder, state)
    with path.open('a', newline='') as f:
        writer = csv.writer(f)
        while state['step'] < limit:
            start = time.perf_counter()
            metrics = update(state, condition)
            writer.writerow([*metrics, time.perf_counter()-start])
            if state['step'] in (64, 256, 512, 1024):
                f.flush()
                checkpoint(folder, state)
    return state


def evaluate(folder, state, arm):
    hits = {}
    for condition in (['intact', 'shuffled'] if arm == 'connected' else ['cut']):
        sender, receiver, rows = trial(state, condition, evaluation=True)
        hits[condition] = int(rows['reward'].sum())
        with (folder / (condition+'.csv')).open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['seed', 'trial', 'condition', *rows])
            writer.writerows((state['seed'], i, condition, *row)
                             for i, row in enumerate(zip(*rows.values())))
    save_json(folder / 'tables.json', dict(sender=sender[1].tolist(), receiver=receiver[1].tolist()))
    if arm == 'connected':
        exact = float(np.trace(sender[1] @ receiver[1]) / 4)
        if abs(exact - hits['intact']/EVAL) > .04:
            raise ValueError(f'Inspect mechanism gap against {exact}')
        save_json(folder / 'mechanism.json', dict(expected_accuracy=exact))
    return hits


def run_arm(folder, config, resume):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'manifest.json'
    if path.exists():
        record = json.loads(path.read_text())
        if not resume or record['config'] != config:
            raise ValueError(f'Existing run or changed config in {folder}')
        if record['status'] == 'complete':
            return record['hits']
        record['restarts'].append(dict(time=now(), reason=resume, previous=record['status']))
    else:
        record = dict(config=config, start=now(), restarts=[])
    record.update(status='running')
    save_json(path, record)
    try:
        arm = config['arm']
        state = train(folder, config['seed'], 'intact' if arm == 'connected' else 'cut')
        hits = evaluate(folder, state, arm)
        record.update(status='complete', hits=hits)
        return hits
    except BaseException as error:
        record.update(status=type(error).__name__)
        raise
    finally:
        record.update(end=now(), gpu_bytes=0)
        if platform.system() == 'Linux':
            import resource
            record['process_peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        save_json(path, record)


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['check', *SEEDS])
    parser.add_argument('--resume', metavar='REASON')
    args = parser.parse_args()
    tests = integrity()
    print(json.dumps(tests))
    if args.stage == 'check':
        return
    if git('status', '--porcelain'):
        parser.error('Record changes in git before training')
    base = dict(protocol='G001 1.0', stage=args.stage, commit=git('rev-parse', 'HEAD'),
                dirty_diff='', device='CPU', platform=platform.platform(),
                python=platform.python_version(), numpy=np.__version__, rng='PCG64',
                streams=STREAMS, batch=BATCH, updates=1024, evaluation=EVAL, checks=tests)
    root = Path('runs/G001')
    results = []
    for seed in SEEDS[args.stage]:
        hits = {}
        for arm in ('connected', 'cut'):
            print(seed, arm, flush=True)
            hits.update(run_arm(root/str(seed)/arm, dict(base, seed=seed, arm=arm), args.resume))
        results.append([seed, EVAL, hits['intact'], hits['shuffled'], hits['cut']])
    with (root / (args.stage+'.csv')).open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow('seed trials intact_hits shuffled_hits cut_hits'.split())
        writer.writerows(results)


if __name__ == '__main__':
    main()
