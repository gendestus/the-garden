"""M1 pilot on Debian. Run only after protocol merge. No confirmation seeds."""
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import subprocess
import time

import numpy as np
import scipy
from scipy.stats import t

from .batch import Batch, FOUNDERS, N, initial, draws
from .verify import verify, restart

REPS, CANDIDATES, GENERATIONS, HORIZON = 8, 32, 512, 2048
MAPS = 4
CHECKPOINTS = (0, 16, 32, 64, 128, 256, 384, 512)
DEVELOPMENT = tuple(range(94000, 94064))
ROOT = Path("runs/M1/pilot")
PUBLIC = Path("artifacts/M1-pilot")


def script(batch, coin):
    """Choose a local action without observing the global population count."""
    s = batch.s
    cells, neighbors, valid = batch.cells()
    targets = cells[:, :, 1:]
    free = valid[:, :, 1:] & (neighbors[:, :, 1:] < 0)
    spring = s["spring"][batch.rows[:, :, None], targets]
    food = s["ground"][batch.rows[:, :, None], targets] > 0
    bud = s["energy"] >= 24
    # Bud anywhere free. For movement, prefer food before spring tie-breaking.
    rank = spring.astype(int) + 2 * (food & ~bud[:, :, None])
    best = free & (rank == np.where(free, rank, -1).max(2, keepdims=True))
    index = (best.cumsum(2) > (coin * best.sum(2))[:, :, None]).argmax(2)
    action = np.where(free.any(2), 4 + 3 * index + 2 * bud, 0)
    local = s["ground"][batch.rows, s["pos"]] > 0
    action = np.where(local & (s["pack"] < 2), 1, action)
    return np.where((s["energy"] <= 16) & (s["pack"] > 0), 3, action)


def uniform(batch, coin):
    _, neighbors, valid = batch.cells()
    options = valid[:, :, 1:]
    occupied = neighbors[:, :, 1:] >= 0
    empty = options & ~occupied
    directional = np.stack([empty, options & occupied, empty], axis=3)
    menu = np.concatenate([np.ones((*coin.shape, 4), bool),
                           directional.reshape(*coin.shape, 12)], axis=2)
    return (menu.cumsum(2) > (coin * menu.sum(2))[:, :, None]).argmax(2)


def simulate(job):
    seeds, policies, mode, horizon, log, *options = job
    full_horizon = bool(options and options[0])
    state = initial(seeds)
    engine = Batch
    if mode == "relu":
        from .nonlinear import Nonlinear
        engine = Nonlinear
        state["genes"] = np.zeros((len(seeds), N, 1, 127))
    if policies is not None:
        state["genes"][:, :FOUNDERS] = policies
    batch = engine(state)
    controller = {"script": script, "uniform": uniform, "genes": None, "relu": None}[mode]
    stream = open(log, "w") if log else None
    try:
        for tick in range(horizon):
            noise = draws(seeds, tick, state["genes"].shape[-2:])
            action = controller(batch, noise[1]) if controller else None
            _, _, _, child, parents = batch.step(noise, action)
            if stream:
                for row, slot in zip(*np.nonzero(child)):
                    stream.write(f"{seeds[row]},{tick+1},{batch.s['identity'][row,slot]},"
                                 f"{parents[row,slot]},{batch.s['family'][row,slot]}\n")
            if not full_horizon and not batch.s["energy"].any():
                break
    finally:
        if stream:
            stream.close()
    live = batch.s["energy"] > 0
    return [dict(seed=int(seed), occupancy=float(batch.occupancy[i] / horizon),
                 final=int(live[i].sum()), births=int(batch.births[i]),
                 deaths=int(FOUNDERS + batch.births[i] - live[i].sum()),
                 families=len(np.unique(batch.s["family"][i, live[i]])))
            for i, seed in enumerate(seeds)]


def evaluate(pool, seeds, mode, policies=None, logdir=None, horizon=HORIZON, width=4, full_horizon=False):
    jobs = []
    for i in range(0, len(seeds), width):
        log = logdir / f"{mode}-{i}.csv" if logdir else None
        weights = policies[i:i+width] if policies is not None else None
        jobs.append((seeds[i:i+width], weights, mode, horizon, log, full_horizon))
    return [row for group in pool.map(simulate, jobs, chunksize=1) for row in group]


def founders(rep):
    return np.random.default_rng([300000, rep]).uniform(-1, 1, (CANDIDATES, FOUNDERS, 7, 8))


def offspring(population, scores, rep, generation):
    rng = np.random.default_rng([400000, rep, generation])
    prob = scores / scores.sum() if scores.sum() else None
    selected = rng.choice(len(scores), len(scores), p=prob)
    return population[selected] + rng.normal(0, .1, population.shape)


def train_one(args):
    rep, generation, population, horizon = args
    seeds = [100000 + MAPS * (rep * GENERATIONS + generation) + i for i in range(MAPS)]
    # Keep 16 worlds per worker, with identical map draws across communities.
    rows = []
    for group in np.split(population, len(population) * MAPS // 16):
        rows.extend(simulate((seeds * len(group), np.repeat(group, MAPS, axis=0),
                              "genes", horizon, None)))
    scores = np.asarray([r["occupancy"] for r in rows]).reshape(-1, MAPS).mean(1)
    return offspring(population, scores, rep, generation), scores


def summary(evolved, script_rows, first_seed=200000):
    if len(evolved) != 64 or [r["seed"] for r in evolved] != list(range(first_seed, first_seed + 64)):
        raise ValueError("Expected all 64 ordered pilot maps")
    if [r["seed"] for r in script_rows] != [r["seed"] for r in evolved]:
        raise ValueError("Unpaired maps")
    def means(rows):
        return {k:float(np.mean([r[k] for r in rows]))
                for k in ("occupancy", "final", "families", "births", "deaths")}
    gaps = np.array([a["occupancy"] - b["occupancy"]
                     for a, b in zip(evolved, script_rows)]).reshape(REPS, 8).mean(1)
    delta = float(gaps.mean())
    margin = float(t.ppf(.975, REPS - 1) * gaps.std(ddof=1) / np.sqrt(REPS))
    inhabited = sum(r["final"] > 0 for r in evolved)
    return dict(evolved=means(evolved), script=means(script_rows), inhabited=inhabited,
                script_inhabited=sum(r["final"] > 0 for r in script_rows), maps=64,
                paired_gap=delta, roster_gaps=gaps.tolist(), interval95=[delta-margin, delta+margin],
                pilot_pass=inhabited >= 58 and delta > 0)


def write(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_state(path, generation, pop, history):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        np.savez(f, generation=generation, pop=pop, history=history)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def observe(pool, generation, pop):
    """Read-only longitudinal diagnostic. Never rank or select by these maps."""
    frozen = pop[:, 0].copy()
    np.save(ROOT / f"rosters-{generation}.npy", frozen, allow_pickle=False)
    rows = evaluate(pool, DEVELOPMENT, "genes", np.repeat(frozen, 8, axis=0))
    per_rep = np.array([row["occupancy"] for row in rows]).reshape(REPS, 8).mean(1)
    result = dict(generation=generation, occupancy=float(per_rep.mean()),
                  occupancy_by_replicate=per_rep.tolist(),
                  inhabited=sum(row["final"] > 0 for row in rows),
                  mean_terminal_families=float(np.mean([row["families"] for row in rows])))
    write(ROOT / f"development-{generation}.json", result)
    print("Development", generation, result["occupancy"], flush=True)


def train(pool):
    path = ROOT / "training.npz"
    if path.exists():
        with np.load(path, allow_pickle=False) as saved:
            gen, pop, history = int(saved["generation"]), saved["pop"], saved["history"]
    else:
        gen = 0
        pop = np.stack([founders(r) for r in range(REPS)])
        history = np.zeros((GENERATIONS, REPS, CANDIDATES))
        observe(pool, 0, pop)
    started = time.perf_counter()
    for g in range(gen, GENERATIONS):
        start = time.perf_counter()
        results = pool.map(train_one, [(r,g,pop[r],HORIZON) for r in range(REPS)])
        pop = np.stack([p for p,_ in results])
        history[g] = np.stack([s for _,s in results])
        # Commit the generation only after its diagnostic has been written.
        if g+1 in CHECKPOINTS:
            observe(pool, g+1, pop)
        save_state(path, g+1, pop, history)
        average = (time.perf_counter()-started)/(g+1-gen)
        elapsed = time.perf_counter()-start
        print(f"Generation {g+1}/{GENERATIONS} mean {history[g].mean():.3f} "
              f"{elapsed:.1f}s, estimated {(GENERATIONS-g-1)*average/60:.1f} min left", flush=True)
    write(PUBLIC / "curve.json", history.mean(2).tolist())
    diagnostics = [
        json.loads((ROOT / f"development-{g}.json").read_text()) for g in CHECKPOINTS
    ]
    write(PUBLIC / "development.json", diagnostics)
    return pop[:, 0].copy()


def main():
    paths = sorted(Path("garden_agency").glob("*.py")) + [
        Path(p) for p in ("world.py","ecology.py","colony.py","docs/M1-pilot.md","pilot_m1.sh")]
    manifest = dict(code={str(p):sha(p) for p in paths}, python=platform.python_version(),
                    numpy=np.__version__, scipy=scipy.__version__,
                    commit=subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip())
    ROOT.mkdir(parents=True, exist_ok=True)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    report = PUBLIC / "summary.json"
    if report.exists():
        raise SystemExit("Pilot already recorded. Review artifacts/M1-pilot/summary.json")
    record = PUBLIC / "manifest.json"
    if record.exists() and json.loads(record.read_text()) != manifest:
        raise SystemExit("Pilot provenance changed. Do not mix runs.")
    write(record, manifest)
    verify("numpy")
    restart("numpy")
    with mp.get_context("spawn").Pool(REPS) as pool:
        dev = list(range(93000, 93032))
        start = time.perf_counter()
        control = evaluate(pool, dev, "script")
        random = evaluate(pool, dev, "uniform")
        # Full horizon check of the trained-policy execution path using fresh weights.
        fresh = evaluate(pool, dev, "genes")
        check = dict(seconds=time.perf_counter()-start)
        for key, rows in [("script",control), ("uniform",random), ("fresh",fresh)]:
            check[key] = float(np.mean([r["occupancy"] for r in rows]))
        write(PUBLIC / "preflight.json", check)
        print("Preflight", check, flush=True)
        if not check["uniform"] < check["script"] < N:
            write(report, dict(status="blocked", preflight=check))
            return
        frozen = train(pool)
        np.save(ROOT / "frozen.npy", frozen, allow_pickle=False)
        seeds = list(range(200000, 200064))
        evolved = evaluate(pool, seeds, "genes", np.repeat(frozen, 8, axis=0), ROOT)
        baseline = evaluate(pool, seeds, "script", logdir=ROOT)
        write(ROOT / "worlds.json", dict(evolved=evolved, script=baseline))
        result = summary(evolved, baseline)
        dev = {row["generation"]: np.array(row["occupancy_by_replicate"])
               for row in json.loads((PUBLIC / "development.json").read_text())}
        delta = dev[512] - dev[128]
        result["development_512_minus_128"] = dict(mean=float(delta.mean()),
                                                   by_replicate=delta.tolist())
        result.update(status="complete", files={p.name:sha(p) for p in sorted(ROOT.iterdir())
                      if p.is_file() and p.suffix in (".csv",".npz",".npy",".json")})
        write(report, result)
        print("Pilot pass", result["pilot_pass"], "inhabited", result["inhabited"],
              "paired gap", result["paired_gap"])


if __name__ == "__main__":
    main()
