# Methods and parameters

A summary of the computations in the notebooks, with the functions of `src/guadalupe_flood` that implement them. The paper gives the full description and references.

## Grid and flow routing (Part 2; `hydrology.py`)

* Grid: 30 m cells in NAD83 / UTM zone 14N (EPSG:26914), built from the 10 m DEM of the basin.
* Mapped rivers and streams are burned 5 m into the DEM, depressions are filled by morphological reconstruction by erosion (`fill_depressions`) and each cell drains to its steepest-descent neighbour (D8, `d8_receivers`); flats are routed to their nearest drained neighbour.
* Flow accumulation is computed by topological fronts (`flow_accumulation`). Cells draining 10 km² or more form the river network, the end of every flow path; cells draining 1 km² or more carry channel flow.
* Hillslope velocity follows the upland method, $V = k\,S^{0.5}$ with $S$ in per cent and $k$ from NLCD land cover (FHWA HEC-22; for example 0.213 m s⁻¹ for short grass, 0.491 for unpaved and 0.619 for paved surfaces), bounded to 0.01 to 2 m s⁻¹. Channel velocity is proportional to $S^{0.5}A^{0.5}$, scaled to a mean of 1 m s⁻¹ and bounded to 0.3 to 3 m s⁻¹ (`flow_velocity`).
* The time to cross a D8 step uses the mean slowness of the cell and its receiver (`step_travel_time`). Times and lengths are summed along each path to the river by pointer jumping (`pointer_jump`), which also returns the river cell where each path ends.
* HAND is the height of a cell above that river cell (`height_above_nearest_drainage`). Flow time is grouped into isochrone bands with breaks at 0.5, 1, 2 and 4 h (`isochrone_band`). Warning lead time is the flow time from the upstream catchment. The wetness index is $\mathrm{TWI} = \ln(a / \tan\beta)$ (`topographic_wetness_index`).

## Kerr County hazard index (Part 3; `ahp.py`, `scoring.py`)

Each criterion $x_i$ is scored 1 (low hazard) to 5 (high hazard), from physical breaks or study-area quintiles (`scoring.KERR_RECLASS`). Cells whose runoff never meets a river take score 1 for HAND, flow length and the river-flow proxy.

Published AHP weights of nine studies are mapped to the eight criteria and fitted by the log-linear model

$$\log w_{sc} = a_s + b_c,$$

with a study effect $a_s$ and a criterion effect $b_c$, so each study contributes only the ratios among the criteria it used (`literature_consensus`). Ratios of the consensus weights are rounded to Saaty's 1 to 9 scale (`matrix_from_weights`), and the weights are the normalised principal eigenvector of the matrix (`eigen_weights`), with

$$CI = \frac{\lambda_{max} - n}{n - 1}, \qquad CR = \frac{CI}{RI_n}.$$

For the eight criteria, $\lambda_{max} = 8.098$, $CI = 0.014$ and $CR = 0.0099$. The weighted score and the hazard index are

$$S = \frac{\sum_i w_i x_i}{\sum_i w_i}, \qquad H = \frac{S - 1}{4},$$

where a missing score drops its weight from the denominator (`weighted_linear_combination`, `hazard_index`). Fluvial criteria carry 0.346 of the weight and pluvial criteria 0.654. Five classes follow natural breaks of $S$ at 1.866, 2.268, 2.648 and 3.110 (`fit_breaks`, `classify`).

## Checks of the hazard index (Part 3; `metrics.py`)

* July 2025 extent: for each high-water mark rated Excellent or Good, the stage is the water-surface elevation (NAVD88, or cell elevation plus height above ground) minus the elevation of the river cell its cell drains to. Stages are carried along the river network to every river cell within 3 km of a mark; farther reaches are unobserved. A cell draining to a staged river cell is flooded when its HAND does not exceed the stage and it connects to the river through other flooded cells (HAND principle).
* Agreement: AUC by the Mann-Whitney statistic (`rank_auc`); hit rate, false alarm ratio and critical success index of the High and Very High classes (`contingency_scores`); frequency ratios against the FEMA Special Flood Hazard Area (`frequency_ratio`).
* Logistic regression: standardised criteria, collinear criteria removed at a variance inflation factor above 10 (HAND kept, `variance_inflation`), 25,000 flooded and 25,000 dry cells, L2 penalty with C = 1, 200 bootstrap fits for coefficient intervals and 5-fold cross-validation over 3 km spatial blocks (`spatial_blocks`).
* Sensitivity: each weight multiplied by 0.8 and 1.2 with the others rescaled (`renormalise`), plus the unrounded consensus and equal weights.

## Basin-wide screening index (Part 3, basin notebook)

Seven criteria (HAND, mean daily rainfall, flow time, TWI, slope, imperviousness and clay) are weighted from expert judgements (`literature.BASIN_PAIRWISE`): 0.325, 0.191, 0.191, 0.115, 0.069, 0.067 and 0.042, with $\lambda_{max} = 7.061$ and $CR = 0.008$. Class breaks of the score fall at 2.018, 2.455, 2.944 and 3.569 on a range of 1.042 to 5.0. The index is a screening tool and is not validated against event data.

## Exposure (Part 4; `exposure.py`)

* 2020 block populations are shared among residential buildings in proportion to footprint area times floors (`residential_weight`, `dasymetric_population`); blocks without a residential building share by footprint area.
* Four components per cell (residents, footprint area, road length, facilities) are divided by their 99th percentile over cells where they are positive, capped at one and averaged with equal weights (`exposure_index`).

## Vulnerability and risk (Part 5; `social.py`, `exposure.py`)

* $V_{dem}$: mean percentile rank of ACS indicators across block groups (`demographic_vulnerability`, signs in `VULNERABILITY_SIGNS`); $V_{acc}$: percentile rank of the distance to the nearest emergency or medical facility; $V_{warn}$: percentile rank of the warning lead time, shorter being more vulnerable.
* $V = (V_{dem} + V_{acc} + V_{warn}) / 3$ (`vulnerability_index`).
* For each 2020 block, $H$ and $V$ are exposure-weighted means of the cells (`exposure_weighted_mean`), $E$ is the summed cell exposure divided by its 99th percentile and capped at one, and $R = H \times E \times V$ (`risk_index`).
* Representation ratio: share of a population group living in a class divided by the share of all residents in that class (`representation_ratio`).
* Bivariate maps use terciles with tied values kept together (`tercile_classify`, `bivariate_class`); Spearman correlations carry 95% intervals from the Fisher transformation (`spearman_with_ci`).
* Concentration curves rank block groups from the most to the least vulnerable; the concentration index is $CI = 2\int_0^1 L(p)\,dp - 1$, positive when residents on High or Very High land are concentrated among the more vulnerable (`concentration_curve`, `concentration_index`).
