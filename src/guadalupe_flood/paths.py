"""Project folder layout shared by all notebooks."""
from __future__ import annotations

import os
from pathlib import Path

ROOT_ENV = 'GUADALUPE_ROOT'


def find_root(default: Path | None = None) -> Path:
    """Return the project root: the folder that holds ``Input_data``.

    Order of search: the ``GUADALUPE_ROOT`` environment variable, ``default`` (the repository's
    ``data/`` folder when the notebooks run from ``notebooks/``), then every parent of the current
    folder that holds both ``Input_data`` and ``Guadalupe_flooding``.
    """
    env = os.environ.get(ROOT_ENV)
    if env and Path(env).exists():
        return Path(env)
    default = Path(default) if default is not None else Path.cwd().resolve().parent / 'data'
    if (default / 'Input_data').is_dir():
        return default
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / 'Input_data').is_dir() and (p / 'Guadalupe_flooding').is_dir():
            return p
    raise FileNotFoundError('Project root not found. Place the base layers in data/Input_data '
                            f'(see data/README.md) or set {ROOT_ENV}.')


def project_dirs(root: Path, create: bool = False) -> dict[str, Path]:
    """Folders used by the notebooks, keyed as in the notebooks' ``D`` dictionary."""
    flood = Path(root) / 'Guadalupe_flooding'
    inp, inter, out = flood / 'Input_data', flood / 'Intermediate_data', flood / 'Output_data'
    d = {
        'in': inp, 'study': inp / 'Study_area', 'rain': inp / 'Rainfall_PRISM',
        'bldg': inp / 'Buildings_Overture', 'soil': inp / 'Soil_SoilGrids', 'ssurgo': inp / 'Soil_SSURGO',
        'infra': inp / 'Infrastructure_Overture', 'valid': inp / 'Validation', 'acs': inp / 'ACS_2020_2024',
        'tiger': inp / 'TIGER_2024', 'int': inter, 'grid': inter / 'Grid', 'crit': inter / 'Criteria',
        'out': out, 'out_r': out / 'Rasters', 'out_v': out / 'Vectors', 'out_t': out / 'Tables',
        'fig': flood / 'Output_Figures', 'nb': flood / 'Notebooks', 'docs': flood / 'Docs',
    }
    if create:
        for p in d.values():
            p.mkdir(parents=True, exist_ok=True)
    return d
