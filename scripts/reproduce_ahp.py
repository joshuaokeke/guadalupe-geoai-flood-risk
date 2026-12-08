"""Print the pairwise comparison matrices and weights of both hazard models.

Needs no project data: the Kerr County matrix is derived from the published weights in
src/guadalupe_flood/literature.py, and the basin matrix from the expert judgements stored there.

    python scripts/reproduce_ahp.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from guadalupe_flood import ahp, literature as lit  # noqa: E402


def show(title, codes, A, consensus=None):
    res = ahp.ahp(codes, A)
    print(f'\n{title}')
    print(pd.DataFrame(np.vectorize(ahp.saaty_text)(A), index=codes, columns=codes).to_string())
    tab = pd.DataFrame({'weight': res['weights']})
    if consensus is not None:
        tab.insert(0, 'literature_consensus', pd.Series(consensus))
    print(tab.round(3).to_string())
    print(f"lambda_max = {res['lambda_max']:.3f}, CI = {res['CI']:.4f}, CR = {res['CR']:.4f}")
    return res


w_lit = ahp.literature_consensus(lit.PUBLISHED_WEIGHTS, lit.KERR_CODES)
res = show('Kerr County hazard model (judgements derived from nine published studies)',
           lit.KERR_CODES, ahp.matrix_from_weights(w_lit, lit.KERR_CODES), w_lit)
for part in ('fluvial', 'pluvial'):
    print(f"{part} weight: {sum(v for c, v in res['weights'].items() if lit.KERR_COMPONENT[c] == part):.3f}")
show('Basin-wide screening index (expert judgements)', lit.BASIN_CODES,
     ahp.matrix_from_judgements(lit.BASIN_CODES, lit.BASIN_PAIRWISE))
