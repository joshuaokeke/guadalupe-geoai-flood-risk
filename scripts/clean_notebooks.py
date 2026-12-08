"""Remove outputs, execution counts and machine-specific metadata from the notebooks.

Run before every commit so that no local paths, warnings or large images enter the history:

    python scripts/clean_notebooks.py            # cleans notebooks/*.ipynb in place
    python scripts/clean_notebooks.py --check    # exits with status 1 if a notebook holds outputs
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

NOTEBOOK_DIR = Path(__file__).resolve().parents[1] / 'notebooks'
KEEP_NOTEBOOK_METADATA = {'kernelspec', 'language_info'}


def clean(nb: dict) -> dict:
    for cell in nb.get('cells', []):
        cell['metadata'] = {}
        if cell.get('cell_type') == 'code':
            cell['outputs'] = []
            cell['execution_count'] = None
    meta = nb.get('metadata', {})
    nb['metadata'] = {k: v for k, v in meta.items() if k in KEEP_NOTEBOOK_METADATA}
    nb['metadata']['kernelspec'] = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
    if 'language_info' in nb['metadata']:
        nb['metadata']['language_info'] = {'name': 'python'}
    return nb


def is_clean(nb: dict) -> bool:
    return all(not c.get('outputs') and c.get('execution_count') is None
               for c in nb.get('cells', []) if c.get('cell_type') == 'code')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--check', action='store_true', help='report notebooks with outputs, change nothing')
    ap.add_argument('paths', nargs='*', type=Path, help='notebooks (default: notebooks/*.ipynb)')
    args = ap.parse_args()
    paths = args.paths or sorted(NOTEBOOK_DIR.glob('*.ipynb'))
    dirty = []
    for p in paths:
        nb = json.loads(p.read_text(encoding='utf-8'))
        if args.check:
            if not is_clean(nb):
                dirty.append(p)
            continue
        p.write_text(json.dumps(clean(nb), indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        print(f'cleaned {p.name}')
    if dirty:
        print('Notebooks with outputs:', ', '.join(p.name for p in dirty))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
