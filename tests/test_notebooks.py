"""Checks that the shared notebooks hold no outputs, local paths or credentials and still parse."""
import ast
import json
import re
from pathlib import Path

import pytest

NB_DIR = Path(__file__).resolve().parents[1] / 'notebooks'
NOTEBOOKS = sorted(NB_DIR.glob('*.ipynb'))
ORDER = ['01_Setup_and_Data_Download', '02_Flood_Factors_and_Isochrones', '03_Hazard_AHP_HWM_Check',
         '03_AHP_Flood_Risk_Model', '04_Exposure', '04_Building_Exposure',
         '05_Vulnerability_Risk_Bivariate', '05_ACS_Socioeconomic_Bivariate']


def test_all_notebooks_present():
    assert sorted(p.stem for p in NOTEBOOKS) == sorted(ORDER)


@pytest.mark.parametrize('path', NOTEBOOKS, ids=lambda p: p.stem)
def test_notebook_is_clean_and_parses(path):
    nb = json.loads(path.read_text(encoding='utf-8'))
    text = path.read_text(encoding='utf-8')
    assert not re.search(r'[A-Za-z]:\\\\(Users|GEOPLATFORM)', text), 'local Windows path'
    assert not re.search(r"CENSUS_KEY\s*=\s*['\"][0-9a-f]{20,}", text), 'hard-coded API key'
    for cell in nb['cells']:
        if cell['cell_type'] != 'code':
            continue
        assert cell['outputs'] == [] and cell['execution_count'] is None
        src = ''.join(cell['source'])
        ast.parse('\n'.join(l for l in src.split('\n') if not l.lstrip().startswith(('%', '!'))))
