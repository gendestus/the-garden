"""M1 development and qualification only. No evolution loop or pilot maps."""
import json
import multiprocessing as mp
import platform
import subprocess
import time
from pathlib import Path

import numpy as np

from .batch import Batch, FOUNDERS, N, initial, draws
from .pilot import sha, write
from .verify import check, restart

ROOT = Path("runs/M1/qualification")
PUBLIC = Path("artifacts/M1-qualification")
PANEL = {"development": 810000, "qualification": 820000}
ARMS = ("script", "linear")
TICKS = 2048


def genome():
    # Columns: intercept, energy/16, inventory/2, local food, target food,
    # occupied neighbor, neighbor inventory/2, target spring.
    weights = np.zeros((7, 8))
    weights[1, [0, 3]] = [-2, 6]
    weights[2, 0] = -4
    weights[3, [0, 2]] = [-2, 16]
    weights[4, [0, 4, 7]] = [1, 1, .5]
    weights[5, 0] = -4
    weights[6, [0, 1, 4, 7]] = [8 - 20*31.5, 320, 1, .5]
    return 16 * weights


def breeder(batch, coin):
    s = batch.s
    cells, neighbors, valid = batch.cells()
    targets = cells[:, :, 1:]
    free = valid[:, :, 1:] & (neighbors[:, :, 1:] < 0)
    spring = s["spring"][batch.rows[:, :, None], targets]
    food = s["ground"][batch.rows[:, :, None], targets] > 0
    rank = np.where(free, 2*food + spring, -1)
    best = free & (rank == rank.max(axis=2, keepdims=True))
    direction = (best.cumsum(2) > (coin * best.sum(2))[:, :, None]).argmax(2)
    available = free.any(2)
    action = np.where(available, 4 + 3*direction, 0)
    local = s["ground"][batch.rows, s["pos"]] > 0
    action = np.where(local, 1, action)
    action = np.where(s["pack"] > 0, 3, action)
    return np.where(available & (s["energy"] >= 32), 6 + 3*direction, action)


def simulate(job):
    seeds, arm, ticks = job
    if arm not in ARMS or ticks % 4 or ticks <= 0:
        raise ValueError("Invalid arm or horizon")
    state = initial(seeds, springs=64)
    if arm == "linear":
        state["genes"][:, :FOUNDERS] = genome()
    batch = Batch(state)
    size = len(seeds)
    depth = np.zeros((size, N), dtype=np.int64)
    hist = [{} for _ in seeds]
    late_hist = [{} for _ in seeds]
    # Q3 sum, Q4 sum, late mortality, cap denials, ticks at cap, peak
    stats = np.zeros((6, size), dtype=np.int64)
    q3, q4, deaths, denied, full, peak = stats
    for t in range(ticks):
        noise = draws(seeds, t)
        forced = breeder(batch, noise[1]) if arm == "script" else None
        _, _, dead, child, parents = batch.step(noise, forced)
        late = t >= ticks//2
        if child.any():
            # Newborn identity and parent ID are distinct from reusable slot indices.
            for row, slot in zip(*np.nonzero(child)):
                parent = np.flatnonzero(batch.s["identity"][row] == parents[row, slot]).item()
                generation = int(depth[row, parent])
                depth[row, slot] = generation + 1
                for table in ((hist, late_hist) if late else (hist,)):
                    table[row][generation] = table[row].get(generation, 0) + 1
        live = batch.s["energy"] > 0
        if late:
            count = live.sum(1)
            stats[int(t >= 3*ticks//4)] += count
            deaths += dead.sum(1)
            denied += batch.cap_denied.sum(1)
            full += count == N
            np.maximum(peak, count, out=peak)
        if not live.any():
            break
    rows = []
    for i, seed in enumerate(seeds):
        alive = live[i]
        final = int(alive.sum())
        births = int(batch.births[i])
        if sum(hist[i].values()) != births:
            raise RuntimeError("Birth accounting mismatch")
        rows.append(dict(seed=int(seed), final=final, founders=int((alive & (depth[i]==0)).sum()),
                         families=len(np.unique(batch.s["family"][i, alive])),
                         max_depth=max(hist[i], default=-1)+1,
                         births_by_parent_depth=hist[i], late_births_by_parent_depth=late_hist[i],
                         deaths=FOUNDERS+births-final, late_deaths=int(deaths[i]),
                         late_descendant_births=sum(v for k,v in late_hist[i].items() if k>0),
                         late_cap_denied=int(denied[i]), late_full_ticks=int(full[i]),
                         late_peak=int(peak[i]), q3=float(q3[i]*4/ticks), q4=float(q4[i]*4/ticks),
                         change=float((q4[i]-q3[i])*4/ticks), late=float((q3[i]+q4[i])*2/ticks)))
    return rows


def assess(rows, first):
    totals = {}
    expected = list(range(first, first+64))
    for arm in ARMS:
        panel = rows[arm]
        if [r["seed"] for r in panel] != expected:
            raise ValueError("Incomplete, reordered or unpaired panel")
        def total(key):
            return sum(r[key] for r in panel)
        totals[arm] = dict(inhabited=sum(r["final"] > 0 for r in panel),
                           late_mean=total("late")/64, q3=total("q3")/64, q4=total("q4")/64,
                           replacement_maps=sum(r["final"] > 0 and r["late_deaths"] > 0
                                                and r["late_descendant_births"] > 0 for r in panel),
                           cap_denied=total("late_cap_denied"), full_ticks=total("late_full_ticks"),
                           late_peak=max(r["late_peak"] for r in panel))
    s, a = totals["script"], totals["linear"]
    checks = dict(script_survival=s["inhabited"] >= 58, linear_survival=a["inhabited"] >= 58,
                  linear_occupancy=s["late_mean"] > 0 and 10*a["late_mean"] >= 9*s["late_mean"],
                  script_floor=s["late_mean"] >= 40, script_capacity=s["cap_denied"] == 0,
                  script_replacement=s["replacement_maps"] >= 58,
                  script_stability=s["q3"] > 0 and 20*s["q4"] >= 19*s["q3"])
    return dict(arms=totals, checks=checks, passed=all(checks.values()),
                occupancy_ratio=a["late_mean"]/s["late_mean"] if s["late_mean"] else None)


def run_panel(pool, stage):
    start = time.perf_counter()
    first = PANEL[stage]
    panel = {}
    for arm in ARMS:
        panel[arm] = []
        for offset in range(0, 64, 4):
            path = ROOT / f"{stage}-{arm}-{offset}.json"
            seeds = list(range(first+offset, first+offset+4))
            if not path.exists():
                panel[arm].append((path, pool.apply_async(simulate, ((seeds, arm, TICKS),))))
            else:
                panel[arm].append((path, None))
    rows = {}
    for arm, jobs in panel.items():
        rows[arm] = []
        for path, task in jobs:
            if task is not None:
                write(path, task.get())
            rows[arm].extend(json.loads(path.read_text()))
    result = assess(rows, first)
    # Preserve these small paired tables alongside the aggregate gate decision.
    write(PUBLIC / f"{stage}.json", rows)
    result["table_sha256"] = sha(PUBLIC / f"{stage}.json")
    result["session_seconds"] = time.perf_counter()-start
    print(stage, result, flush=True)
    return result


def stages(pool, manifest):
    result = {}
    for stage in ("development", "qualification"):
        if stage == "qualification":
            # Lock the sole development candidate before constructing any new maps.
            lock = dict(genome=genome().tolist(), development=result["development"]["table_sha256"],
                        manifest=manifest)
            path = PUBLIC / "frozen.json"
            if path.exists() and json.loads(path.read_text()) != lock:
                raise RuntimeError("Changed development records or candidate")
            write(path, lock)
        result[stage] = run_panel(pool, stage)
        if not result[stage]["passed"]:
            result["status"] = stage + "_failed"
            break
    else:
        result["status"] = "qualified"
    write(PUBLIC / "summary.json", result)
    return result["status"]


def main():
    if (PUBLIC / "summary.json").exists():
        raise SystemExit("Decision already recorded. Do not rerun or replace the panel.")
    paths = sorted(Path("garden_agency").glob("*.py")) + [Path(name) for name in
             ("world.py","ecology.py","colony.py","qualify_m1.sh","docs/M1-qualification.md")]
    manifest = dict(code={str(p):sha(p) for p in paths}, python=platform.python_version(),
                    numpy=np.__version__, panels=PANEL, ticks=TICKS, genome=genome().tolist(),
                    commit=subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip())
    record = PUBLIC / "manifest.json"
    if record.exists() and json.loads(record.read_text()) != manifest:
        raise SystemExit("Restore original commit, sources and environment to resume")
    if not record.exists() and ROOT.exists() and any(ROOT.iterdir()):
        raise SystemExit("Missing original manifest")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    ROOT.mkdir(parents=True, exist_ok=True)
    write(record, manifest)
    seeds = [98001, 98002]
    state = initial(seeds, springs=64)
    state["genes"][:, :FOUNDERS] = genome()
    check(state, seeds, "numpy", 32)
    restart("numpy")
    with mp.get_context("spawn").Pool(8) as pool:
        status = stages(pool, sha(record))
    print(status, "— review artifacts/M1-qualification/summary.json. Training remains paused.")


if __name__ == "__main__":
    main()
