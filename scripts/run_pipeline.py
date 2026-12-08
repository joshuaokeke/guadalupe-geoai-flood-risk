"""Run the notebooks of the workflow in order.

Each notebook is executed from the notebooks/ folder, so the project root defaults to data/.
Executed copies, with their outputs, are written to executed/ (ignored by git); the notebooks in
notebooks/ stay clean.

    python scripts/run_pipeline.py                     # all eight notebooks
    python scripts/run_pipeline.py --from 03_Hazard    # start from the first name that matches
    python scripts/run_pipeline.py --only 04_Exposure 05_Vulnerability
    python scripts/run_pipeline.py --list
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NB_DIR = REPO / 'notebooks'
OUT_DIR = REPO / 'executed'

ORDER = [
    '01_Setup_and_Data_Download',        # folders, study area, rainfall, soils, buildings, roads, check data
    '02_Flood_Factors_and_Isochrones',   # 30 m grid, D8 routing, HAND, flow time, criteria rasters
    '03_Hazard_AHP_HWM_Check',           # Kerr County hazard H, July 2025 extent, logistic check
    '03_AHP_Flood_Risk_Model',           # basin-wide screening index
    '04_Exposure',                       # Kerr County exposure E
    '04_Building_Exposure',              # basin buildings by screening class
    '05_Vulnerability_Risk_Bivariate',   # Kerr County V, R = H x E x V, bivariate maps
    '05_ACS_Socioeconomic_Bivariate',    # basin social analysis and concentration curves
]


def pick(names: list[str], start: str | None, only: list[str] | None) -> list[str]:
    if only:
        sel = [n for n in names if any(n.startswith(o) for o in only)]
        missing = [o for o in only if not any(n.startswith(o) for n in names)]
        if missing:
            raise SystemExit(f'No notebook starts with: {", ".join(missing)}')
        return sel
    if start:
        idx = next((i for i, n in enumerate(names) if n.startswith(start)), None)
        if idx is None:
            raise SystemExit(f'No notebook starts with {start!r}')
        return names[idx:]
    return names


def run(name: str, timeout: int | None, kernel: str) -> float:
    import nbformat
    from nbclient import NotebookClient

    path = NB_DIR / f'{name}.ipynb'
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=timeout, kernel_name=kernel,
                            resources={'metadata': {'path': str(NB_DIR)}})
    t0 = time.time()
    try:
        client.execute()
    finally:
        OUT_DIR.mkdir(exist_ok=True)
        nbformat.write(nb, OUT_DIR / path.name)
    return time.time() - t0


def main() -> int:
    ap = argparse.ArgumentParser(description='Run the workflow notebooks in order.')
    ap.add_argument('--from', dest='start', help='first notebook (prefix of its name)')
    ap.add_argument('--only', nargs='+', help='run only these notebooks (prefixes)')
    ap.add_argument('--timeout', type=int, default=-1,
                    help='seconds allowed per cell (default: no limit)')
    ap.add_argument('--kernel', default='python3', help='Jupyter kernel name')
    ap.add_argument('--list', action='store_true', help='print the run order and stop')
    args = ap.parse_args()
    if args.list:
        print('\n'.join(ORDER))
        return 0
    for name in pick(ORDER, args.start, args.only):
        print(f'Running {name} ...', flush=True)
        try:
            dt = run(name, None if args.timeout < 0 else args.timeout, args.kernel)
        except Exception as exc:
            print(f'{name} failed: {type(exc).__name__}: {str(exc)[:2000]}')
            print(f'The partly executed copy is in {OUT_DIR / (name + ".ipynb")}')
            return 1
        print(f'  done in {dt / 60:.1f} min')
    return 0


if __name__ == '__main__':
    sys.exit(main())
