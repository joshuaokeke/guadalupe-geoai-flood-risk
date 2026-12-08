# Paper figures and the notebooks that draw them

Every figure is written by the notebooks as PNG to `data/Guadalupe_flooding/Output_Figures/` and as PDF to its `PDF/` sub-folder; the bivariate maps go to the `bivariate/` sub-folder. Figures 1 to 19 are in the main text and Figures 20 to 51 in Appendices A to E.

| Figure | File | Notebook | Content |
|---|---|---|---|
| 1 | `FLOWCHART.jpg` | drawn outside the notebooks | Workflow of the framework |
| 2 | `P1_study_area_map.png` | `01_Setup_and_Data_Download` | Study area |
| 3 | `P1_rainfall_july2025.png` | `01_Setup_and_Data_Download` | PRISM daily rainfall, 1 to 4 July 2025 |
| 4 | `P2_criteria_panel.png` | `02_Flood_Factors_and_Isochrones` | Hazard criteria, flow time and lead time |
| 5 | `P2_flowtime_isochrones.png` | `02_Flood_Factors_and_Isochrones` | Flow-time isochrones, Kerr County |
| 6 | `P3_ahp_matrix_and_evidence.png` | `03_Hazard_AHP_HWM_Check` | Pairwise matrix and published weights |
| 7 | `P3_hazard_maps.png` | `03_Hazard_AHP_HWM_Check` | Hazard index H, fluvial and pluvial parts, classes |
| 8 | `P3_flood_extent_hwm_2025.png` | `03_Hazard_AHP_HWM_Check` | July 2025 extent from high-water marks |
| 9 | `P3_roc_and_logistic.png` | `03_Hazard_AHP_HWM_Check` | ROC curves and logistic check |
| 10 | `P4_buildings_by_risk.png` | `04_Building_Exposure` | Basin buildings by screening class |
| 11 | `P4_buildings_zoom_places.png` | `04_Building_Exposure` | Buildings within 4 km of six town centres |
| 12 | `P4_buildings_population_by_hazard.png` | `04_Exposure` | Kerr County buildings and residents by hazard class |
| 13 | `P4_exposure_profile.png` | `04_Exposure` | Exposure profile by hazard class |
| 14 | `P4_zoom_communities.png` | `04_Exposure` | Ingram, Kerrville and Center Point |
| 15 | `P5_hazard_exposure_vulnerability_risk.png` | `05_Vulnerability_Risk_Bivariate` | H, E, V and block risk classes |
| 16 | `P5_who_is_affected.png` | `05_Vulnerability_Risk_Bivariate` | Representation ratios |
| 17 | `bivariate/P5_bivariate_socioeconomic_<variable>.png`, variables: `med_hh_income`, `pct_poverty`, `pct_unemployed`, `pct_no_vehicle`, `pct_renter`, `pct_mobile`, `pct_less_hs`, `med_home_value` | `05_Vulnerability_Risk_Bivariate` | Bivariate maps, socioeconomic variables (panels a to h) |
| 18 | `bivariate/P5_bivariate_demographic_<variable>.png`, variables: `pct_65plus`, `pct_under5`, `pct_hispanic`, `pct_minority`, `pop_density`, `tract_pct_lep`, `tract_pct_disability` | `05_Vulnerability_Risk_Bivariate` | Bivariate maps, demographic variables (panels a to g) |
| 19 | `P5_spearman_forest.png` | `05_Vulnerability_Risk_Bivariate` | Spearman correlations, Kerr County |
| 20 | `P1_rainfall_distribution.png` | `01_Setup_and_Data_Download` | Rainfall distributions |
| 21 | `P1_soils.png` | `01_Setup_and_Data_Download` | Soil groups and texture |
| 22 | `P1_exposure_inputs.png` | `01_Setup_and_Data_Download` | Exposure inputs |
| 23 | `P1_validation_inputs.png` | `01_Setup_and_Data_Download` | Check data (FEMA zones, high-water marks) |
| 24 | `P2_river_network.png` | `02_Flood_Factors_and_Isochrones` | Modelled and mapped river network |
| 25 | `P2_terrain_profile_slope_area.png` | `02_Flood_Factors_and_Isochrones` | Hypsometry, river profile, slope-area |
| 26 | `P2_time_area_lead_time.png` | `02_Flood_Factors_and_Isochrones` | Time-area diagram and lead time |
| 27 | `P2_flowtime_isochrones_upper_guadalupe.png` | `02_Flood_Factors_and_Isochrones` | Isochrones, Ingram to Kerrville |
| 28 | `P2_criteria_distributions.png` | `02_Flood_Factors_and_Isochrones` | Criterion distributions and scoring breaks |
| 29 | `P2_criteria_correlation.png` | `02_Flood_Factors_and_Isochrones` | Criterion rank correlations |
| 30 | `P3_ahp_literature_weights.png` | `03_Hazard_AHP_HWM_Check` | AHP weights and published shares |
| 31 | `P3_hazard_structure.png` | `03_Hazard_AHP_HWM_Check` | Structure of the hazard index |
| 32 | `P3_hwm_stage_check.png` | `03_Hazard_AHP_HWM_Check` | Stage at the high-water marks |
| 33 | `P3_validation.png` | `03_Hazard_AHP_HWM_Check` | Frequency ratios by hazard class |
| 34 | `P3_ahp_vs_logistic_weights.png` | `03_Hazard_AHP_HWM_Check` | AHP and logistic weights |
| 35 | `P3_sensitivity.png` | `03_Hazard_AHP_HWM_Check` | Weight sensitivity |
| 36 | `P3_ahp_weights.png` | `03_AHP_Flood_Risk_Model` | Weights of the basin screening index |
| 37 | `P4_basin_county_risk_composition.png` | `04_Building_Exposure` | County composition by screening class |
| 38 | `P4_basin_isochrone_heatmap_footprints.png` | `04_Building_Exposure` | Buildings by flow-time band and screening class |
| 39 | `P4_basin_buildings_hand_flowtime_ecdf.png` | `04_Building_Exposure` | Buildings by HAND and flow time |
| 40 | `P4_residents_hand_leadtime_ecdf.png` | `04_Exposure` | Residents by HAND and lead time |
| 41 | `P4_roads_facilities_hazard.png` | `04_Exposure` | Roads and facilities by hazard class |
| 42 | `P4_communities_high_hazard.png` | `04_Exposure` | Communities with most residents at high hazard |
| 43 | `P4_exposure_index.png` | `04_Exposure` | Exposure index |
| 44 | `P5_risk_drivers_by_class.png` | `05_Vulnerability_Risk_Bivariate` | H, E and V by risk class |
| 45 | `P5_hazard_vulnerability_exposure_scatter.png` | `05_Vulnerability_Risk_Bivariate` | Hazard against vulnerability of blocks |
| 46 | `P5_risk_concentration.png` | `05_Vulnerability_Risk_Bivariate` | Concentration of block risk |
| 47 | `P5_vulnerability_correlation.png` | `05_Vulnerability_Risk_Bivariate` | Correlation of vulnerability variables |
| 48 | `P5_block_population_exposure.png` | `05_ACS_Socioeconomic_Bivariate` | Basin residents on High or Very High land |
| 49 | `P5_basin_spearman_forest.png` | `05_ACS_Socioeconomic_Bivariate` | Spearman correlations, basin |
| 50 | `P5_basin_tercile_distributions.png` | `05_ACS_Socioeconomic_Bivariate` | Social variables by screening tercile |
| 51 | `P5_basin_exposure_concentration_curves.png` | `05_ACS_Socioeconomic_Bivariate` | Concentration curves, basin |

Notebooks that study the whole basin and Kerr County write some outputs of the same kind. The Kerr County notebooks keep the names cited in the paper; the basin notebooks prefix theirs with `P3_basin_`, `P4_basin_` or `P5_basin_`, so the two never overwrite each other.
