"""Generate a follow-up study into a fresh directory."""
import argparse
import hashlib
import json
import platform
import tempfile
from pathlib import Path

import numpy as np

import coincidence
import immigrant
from transfer import load_study


def run(study, root, output):
    if output.exists():
        raise FileExistsError(output)
    seeds, pairs, meta = load_study(root)
    modules = ['followup', 'signaling', 'transfer', 'report',
               'coincidence' if study == 'G001-C' else 'immigrant']
    hashes = {m: hashlib.sha256(Path(__file__).with_name(m+'.py').read_bytes()).hexdigest()
              for m in modules}
    meta.update(study=study, version=1, seeds=seeds, numpy=np.__version__,
                python=platform.python_version(), code_sha256=hashes, rng='PCG64')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        out = Path(tmp)/'study'
        out.mkdir()
        if study == 'G001-C':
            meta.update(coincidence.generate(pairs, out))
        elif study == 'G001-D':
            meta.update(immigrant.generate(root, seeds, pairs, out))
        else:
            raise ValueError(study)
        (out/'summary.json').write_text(json.dumps(meta, indent=2, allow_nan=False)+'\n')
        out.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study', choices=['G001-C', 'G001-D'])
    parser.add_argument('--source', type=Path, default=Path('artifacts/G001'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    run(args.study, args.source, args.output or Path('runs')/args.study)
