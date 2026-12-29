"""Headless entry points. Nothing here trains or changes an existing run."""
import argparse
import json

from .archive import digest, replay, run
from .minds import Forager
from .witness import Control, assay, report
from .world import found


def main():
    parser = argparse.ArgumentParser(prog="python -m garden")
    commands = parser.add_subparsers(dest="command", required=True)
    study = commands.add_parser("witness", help="arranged communication controls")
    study.add_argument("--pairs", type=int, default=4)
    study.add_argument("--rows", action="store_true")
    sim = commands.add_parser("run", help="one continuous valley")
    sim.add_argument("--ticks", type=int, default=256)
    sim.add_argument("--record", metavar="PATH")
    for sub, options in ((study, ["control", "forget"]), (sim, ["forager"])):
        sub.add_argument("--mind", choices=options + ["random-gru"], default=options[0])
        sub.add_argument("--seed", type=int, default=0)
        sub.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    commands.add_parser("replay", help="verify a recording").add_argument("path")
    args = parser.parse_args()
    if args.command == "replay":
        world = replay(args.path)
    else:
        if args.mind == "random-gru":
            import torch
            from .neural import Brain, FrozenMind
            torch.manual_seed(args.seed)
            torch.set_num_threads(1)
            mind = FrozenMind(Brain(), args.device)
        else:
            if args.device != "cpu":
                parser.error("--device cuda requires --mind random-gru")
            mind = {"forager": Forager(), "control": Control(), "forget": Control(False)}[args.mind]
        if args.command == "witness":
            data = report(assay(mind, args.pairs, args.seed))
            if not args.rows:
                del data["trials"]
            print(json.dumps(dict(mind=args.mind, seed=args.seed, **data), indent=2))
            return
        world = run(found(args.seed), mind, args.ticks, args.record, controller=args.mind)
    print(json.dumps(dict(tick=world.tick, living=len(world.bodies),
                          total_bodies=world.next_id-1, digest=digest(world))))


if __name__ == "__main__":
    main()
