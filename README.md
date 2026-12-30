# GeoAI framework for post-flood risk and exposure mapping in the Guadalupe River Basin

[![tests](https://github.com/joshuaokeke/guadalupe-geoai-flood-risk/actions/workflows/tests.yml/badge.svg)](https://github.com/joshuaokeke/guadalupe-geoai-flood-risk/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Code for the paper:

> Okeke, O. J., Sharma, S., and Abakah, S. K. *A GeoAI Framework for Post-Flood Risk and Exposure Mapping in the Guadalupe River Basin: Monitoring Data Integration After the July 2025 Texas Hill Country Flood.* Submitted to *Geoenvironmental Disasters*.

Department of Geography and Environmental Studies, Texas State University, San Marcos, Texas, USA.

## Overview

The flash flood of 4 July 2025 on the upper Guadalupe River killed more than 130 people, most of them in Kerr County. This repository holds the complete workflow used to map where flood hazard, exposed assets and social vulnerability coincide, built from open monitoring data on a 30 m grid (NAD83 / UTM zone 14N).

The framework follows **Risk = Hazard × Exposure × Vulnerability** at two scales:

* **Kerr County hazard model.** Eight river (fluvial) and rainfall (pluvial) criteria are scored 1 to 5 and combined by an analytic hierarchy process (AHP). The pairwise judgements are derived from the published weights of nine AHP flood studies by a log-linear consensus rounded to Saaty's scale. The hazard index is checked against the July 2025 flood extent reconstructed from USGS high-water marks by the height-above-nearest-drainage (HAND) principle, against FEMA Special Flood Hazard Areas and against a logistic regression with spatial block cross-validation.
* **Basin-wide screening index.** Seven criteria weighted by expert judgement screen the whole Guadalupe River Basin (15,372 km²) and its 386,359 Overture building footprints.

Exposure combines dasymetric residents, building footprints, roads and critical facilities. Vulnerability combines American Community Survey indicators, distance to emergency services and warning lead time from flow-time isochrones. Bivariate maps, Spearman correlations and concentration curves describe how hazard and social disadvantage overlap.

### Main results

* The literature-based AHP matrix is consistent (CR = 0.010); fluvial criteria carry 0.346 and pluvial criteria 0.654 of the weight.
* Against the extent reconstructed from 227 high-water marks the hazard index reaches AUC = 0.842, and against the FEMA floodplain AUC = 0.809.
* The High and Very High classes cover 29.5% of Kerr County yet hold 94.6% of the marks, 54.1% of 52,015 modelled residents, 50.1% of buildings and 134 of 151 critical facilities, including 42 of 51 camps within the basin.
* Across the basin, the screening index places 22.2% of buildings on High or Very High land.

## Repository layout

```
guadalupe-geoai-flood-risk/
├── notebooks/                 the workflow, Parts 1 to 5 (run in the order below)
├── src/guadalupe_flood/       core methods as tested functions
│   ├── ahp.py                 literature consensus, Saaty rounding, eigenvector weights, consistency
│   ├── literature.py          published weights of the nine studies and the basin judgements
│   ├── scoring.py             criterion scoring, weighted linear combination, classes
│   ├── hydrology.py           depression filling, D8, accumulation, pointer jumping, travel time
│   ├── metrics.py             AUC, contingency scores, frequency ratio, VIF, spatial blocks
│   ├── exposure.py            dasymetric population, exposure index, risk index
│   ├── social.py              terciles, bivariate classes, Spearman intervals, concentration index
│   └── paths.py               project folder layout
├── tests/                     pytest suite (reproduces the paper's AHP weights)
├── scripts/
│   ├── run_pipeline.py        runs the notebooks in order
│   ├── reproduce_ahp.py       prints both AHP matrices and weights without any data
│   └── clean_notebooks.py     strips outputs and local metadata before a commit
├── data/                      project root for inputs and outputs (not tracked; see data/README.md)
├── docs/
│   ├── methods.md             equations and parameters
│   └── figures.md             each paper figure and the notebook that draws it
├── environment.yml            conda environment for the notebooks
├── requirements.txt           pip requirements for the notebooks
└── pyproject.toml             the guadalupe_flood package
```

## Installation

With conda (recommended, because GDAL-based packages install cleanly from conda-forge):

```bash
git clone https://github.com/joshuaokeke/guadalupe-geoai-flood-risk.git
cd guadalupe-geoai-flood-risk
conda env create -f environment.yml
conda activate guadalupe-flood
```

With pip, in Python 3.10 or later:

```bash
pip install -r requirements.txt
pip install -e .
```

## Data

The notebooks download most inputs themselves (PRISM rainfall, SSURGO soils, SoilGrids clay, Overture buildings, roads and places, FEMA flood zones, TIGER places and ACS tables). A few base layers and the USGS high-water-mark export must be placed in `data/` first. [data/README.md](data/README.md) lists every file, its source and its licence.

The ACS download works without a key. A Census API key raises the request limit; set it as an environment variable rather than in a notebook:

```bash
export CENSUS_API_KEY=your_key          # Windows PowerShell: $env:CENSUS_API_KEY = "your_key"
```

To keep the data elsewhere, set `GUADALUPE_ROOT` to the folder that holds `Input_data`.

## Running the workflow

Run the notebooks from the `notebooks/` folder in this order, in JupyterLab or with the runner:

```bash
python scripts/run_pipeline.py                  # all notebooks; executed copies go to executed/
python scripts/run_pipeline.py --from 03_Hazard # resume from a given notebook
```

| Order | Notebook | Scale | What it does |
|---|---|---|---|
| 1 | `01_Setup_and_Data_Download` | basin and Kerr County | Folder tree, basin and study area, census blocks, PRISM rainfall, soils, Overture buildings, roads and places, FEMA zones, high-water marks; writes `flood_config.json` |
| 2 | `02_Flood_Factors_and_Isochrones` | basin grid | 30 m grid, stream burning, depression filling, D8 routing, flow accumulation, HAND, flow length, river-flow proxy, slope, TWI, travel time, isochrones, warning lead time, criterion rasters |
| 3 | `03_Hazard_AHP_HWM_Check` | Kerr County | Literature-based AHP, hazard index H and classes, July 2025 extent from high-water marks, logistic check with spatial cross-validation, FEMA check, weight sensitivity |
| 4 | `03_AHP_Flood_Risk_Model` | basin | Seven-criterion screening index and classes |
| 5 | `04_Exposure` | Kerr County | Dasymetric residents, buildings, roads and facilities by hazard class, exposure index E |
| 6 | `04_Building_Exposure` | basin | Buildings by screening class, flow-time band, county and town |
| 7 | `05_Vulnerability_Risk_Bivariate` | Kerr County | Vulnerability V, block risk R = H × E × V, representation ratios, bivariate maps, Spearman correlations |
| 8 | `05_ACS_Socioeconomic_Bivariate` | basin | Block-group and tract analysis of the screening index, terciles, concentration curves |

The main settings are at the top of each notebook. In Part 1, `RES_M` sets the cell size (60 m gives a quick test run), `STUDY_COUNTIES` the hazard-model study area (`['265']`, Kerr County; `[]` for the whole basin) and `RAIN_DATES` the event days. They are stored in `data/Guadalupe_flooding/flood_config.json` and read by the later parts.

Outputs are written under `data/Guadalupe_flooding/`: rasters, vectors and tables in `Output_data/`, figures in `Output_Figures/` (PNG and PDF). [docs/figures.md](docs/figures.md) maps every figure of the paper to the notebook that draws it.

## Core package and tests

The `guadalupe_flood` package exposes the methods of the notebooks as functions that need no project data, so they can be checked and reused:

```python
from guadalupe_flood import ahp, literature

w_lit = ahp.literature_consensus(literature.PUBLISHED_WEIGHTS, literature.KERR_CODES)
A = ahp.matrix_from_weights(w_lit, literature.KERR_CODES)
result = ahp.ahp(literature.KERR_CODES, A)
print(result['weights'], result['CR'])
```

Run the tests with:

```bash
pip install -e ".[test]"
pytest
```

The suite reproduces the published weights of both models (Kerr County: λmax = 8.098, CR = 0.0099; basin: λmax = 7.061, CR = 0.008), checks the routing on synthetic surfaces and confirms that the shared notebooks hold no outputs, local paths or keys. `python scripts/reproduce_ahp.py` prints both pairwise matrices and weight tables.

| Kerr County criterion | Part | AHP weight |
|---|---|---|
| Height above nearest drainage (HAND) | fluvial | 0.084 |
| Flow length to the river network (FLOWLEN) | fluvial | 0.177 |
| River-flow proxy (QVOL) | fluvial | 0.084 |
| Highest daily rainfall, 1 to 4 July 2025 (RAIN_MAX) | pluvial | 0.153 |
| Flow accumulation (FACC) | pluvial | 0.153 |
| Slope (SLOPE) | pluvial | 0.153 |
| Hydrologic soil group (HSG) | pluvial | 0.073 |
| Impervious surface (IMPERV) | pluvial | 0.122 |

## Contributing

Before committing a notebook, strip its outputs so that no local paths or large images enter the history:

```bash
python scripts/clean_notebooks.py
```

## Citation

If you use this code, please cite the paper above and this repository ([CITATION.cff](CITATION.cff)).

## Licence

The code is released under the [MIT License](LICENSE). Input data keep the licences of their providers (see [data/README.md](data/README.md)); in particular, Overture Maps buildings and transportation data are under the Open Database License (ODbL), and any shared derivative of them must stay under that licence.
