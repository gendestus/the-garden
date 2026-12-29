"""Single-server M1 architecture comparison. No confirmation stage."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import subprocess
import time
import numpy as np
import scipy

from .batch import FOUNDERS, N
from .nonlinear import witness
from .pilot import (CANDIDATES, CHECKPOINTS, GENERATIONS, HORIZON, MAPS, REPS,
                    evaluate, sha, simulate, summary, write)
from .verify import verify, restart

ROOT = Path("runs/M1/paired")
PUBLIC = Path("artifacts/M1-paired")
SHAPES = {"genes": (7, 8), "relu": (1, 127)}
DEV = 520000
HOLDOUT = 530000


def founders(mode, rep, key=540000):
    rng = np.random.default_rng([key, rep, int(mode == "relu")])
    return rng.uniform(-1, 1, (CANDIDATES, FOUNDERS, *SHAPES[mode]))


def generation(job):
    mode, rep, index, pop, ticks, base = job
    first = base + MAPS * (rep * GENERATIONS + index)
    seeds = list(range(first, first + MAPS))
    rows = []
    for group in np.split(pop, len(pop) * MAPS // 16):
        rows.extend(simulate((seeds * len(group), np.repeat(group, MAPS, axis=0),
                              mode, ticks, None)))
    scores = np.array([r["occupancy"] for r in rows]).reshape(-1, MAPS).mean(1)
    prob = scores / scores.sum() if scores.sum() else None
    rng = np.random.default_rng([550000, rep, index, base])
    parents = rng.choice(len(pop), len(pop), p=prob)
    return pop[parents] + rng.normal(0, .1, pop.shape), scores


def frozen_eval(pool, mode, pop, first, logdir=None):
    weights = np.repeat(pop[:, 0], 8, axis=0)
    return evaluate(pool, list(range(first, first+64)), mode, weights, logdir)


def observe(pool, pop, index):
    result = {}
    for mode in SHAPES:
        rows = frozen_eval(pool, mode, pop[mode], DEV)
        np.save(ROOT / f"{mode}-{index}.npy", pop[mode][:, 0], allow_pickle=False)
        means = np.array([r["occupancy"] for r in rows]).reshape(REPS, 8).mean(1)
        result[mode] = dict(occupancy=float(means.mean()), by_rep=means.tolist(),
                            inhabited=sum(r["final"] > 0 for r in rows))
    write(ROOT / f"development-{index}.json", result)


def save(path, pop, history, completed):
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        np.savez(stream, **pop, history=history, completed=completed)
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def train(pool):
    path = ROOT / "paired.npz"
    if path.exists():
        with np.load(path, allow_pickle=False) as state:
            pop = {k: state[k] for k in SHAPES}
            start, history = int(state["completed"]), state["history"]
    else:
        pop = {k: np.stack([founders(k, r) for r in range(REPS)]) for k in SHAPES}
        history = np.zeros((GENERATIONS, 2, REPS, CANDIDATES))
        start = 0
        observe(pool, pop, 0)
    clock = time.perf_counter()
    for i in range(start, GENERATIONS):
        for arm, mode in enumerate(SHAPES):
            jobs = [(mode, r, i, pop[mode][r], HORIZON, 500000) for r in range(REPS)]
            results = pool.map(generation, jobs, chunksize=1)
            pop[mode] = np.stack([p for p,_ in results])
            history[i, arm] = np.stack([scores for _, scores in results])
        if i+1 in CHECKPOINTS:
            observe(pool, pop, i+1)
        save(path, pop, history, i+1)
        average = (time.perf_counter()-clock)/(i+1-start)
        print(f"{i+1}/{GENERATIONS} linear {history[i,0].mean():.3f} "
              f"ReLU {history[i,1].mean():.3f} "
              f"estimated {(GENERATIONS-i-1)*average/3600:.2f} h left", flush=True)
    write(PUBLIC / "curve.json", {k: history[:, j].mean(2).tolist()
                                  for j,k in enumerate(SHAPES)})
    write(PUBLIC / "development.json", {
        str(i): json.loads((ROOT / f"development-{i}.json").read_text()) for i in CHECKPOINTS})
    return pop


def preflight(pool):
    result = dict(witness=witness(), parity=verify("numpy"))
    restart("numpy")
    maps = list(range(96000, 96032))
    for mode in ("script", "uniform"):
        rows = evaluate(pool, maps, mode)
        result[mode] = float(np.mean([r["occupancy"] for r in rows]))
    for mode in SHAPES:
        pop = np.stack([founders(mode, r, 560000) for r in range(REPS)])
        if not (np.isfinite(pop).all() and abs(pop.mean()) < .01 and
                abs(pop.std()-1/np.sqrt(3)) < .01 and np.max(np.abs(pop)) <= 1):
            raise RuntimeError("Unexpected initialization")
        start = time.perf_counter()
        rows = evaluate(pool, list(range(96100, 96228)), mode,
                        np.repeat(pop[:, 0], 16, axis=0), horizon=128, width=16, full_horizon=True)
        seconds = time.perf_counter() - start
        result[mode] = dict(mean=float(pop.mean()), sd=float(pop.std()),
                            occupancy=float(np.mean([r["occupancy"] for r in rows])),
                            seconds=seconds, projected_hours=seconds*8*16*GENERATIONS/3600)
    result["projected_hours"] = sum(result[k]["projected_hours"] for k in SHAPES)
    result["passed"] = result["uniform"] < result["script"] < N
    write(PUBLIC / "preflight.json", result)
    print("Preflight", result, flush=True)
    return result["passed"]


def compare(rows):
    primary = summary(rows["relu"], rows["script"], HOLDOUT)
    linear = summary(rows["genes"], rows["script"], HOLDOUT)
    contrast = summary(rows["relu"], rows["genes"], HOLDOUT)
    return dict(status="complete", pilot_pass=primary["pilot_pass"],
                relu_vs_script=primary,
                linear_vs_script={k:v for k,v in linear.items() if k != "pilot_pass"},
                relu_minus_linear={k:contrast[k] for k in ("paired_gap","roster_gaps","interval95")})


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    report = PUBLIC / "summary.json"
    if report.exists():
        raise SystemExit("Result already recorded. Review " + str(report))
    paths = sorted(Path("garden_agency").glob("*.py")) + [
        Path(p) for p in ("world.py","colony.py","ecology.py","docs/M1-paired.md","train_m1.sh")]
    manifest = dict(code={str(p):sha(p) for p in paths}, python=platform.python_version(),
                    numpy=np.__version__, scipy=scipy.__version__,
                    commit=subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip())
    record = PUBLIC / "manifest.json"
    if record.exists() and json.loads(record.read_text()) != manifest:
        raise SystemExit("Code or environment changed. Resume on the original commit.")
    if not record.exists() and (ROOT / "paired.npz").exists():
        raise SystemExit("Missing original manifest")
    write(record, manifest)
    with mp.get_context("spawn").Pool(REPS) as pool:
        if not preflight(pool):
            write(report, dict(status="blocked"))
            raise SystemExit("Script preflight failed")
        pop = train(pool)
        rows = {k:frozen_eval(pool,k,pop[k],HOLDOUT,ROOT) for k in SHAPES}
        rows["script"] = evaluate(pool, list(range(HOLDOUT,HOLDOUT+64)), "script", logdir=ROOT)
        write(ROOT / "worlds.json", rows)
        result = compare(rows)
        result["files"] = {p.name:sha(p) for p in sorted(ROOT.iterdir()) if p.is_file()}
        write(report, result)
        print("M1 paired pilot pass", result["pilot_pass"], flush=True)


if __name__ == "__main__":
    main()
