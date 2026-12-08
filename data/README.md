# Data

This folder is the project root used by the notebooks. Its contents are not tracked by git, apart from this file: the inputs are large and several carry their own licences. Set the environment variable `GUADALUPE_ROOT` to use another folder with the same layout.

## Layout

```
data/
├── Input_data/                          base layers, supplied before Part 1
│   ├── Input_Shapefiles/
│   │   ├── guadalupe_boundary.shp       Guadalupe River Basin boundary (polygon)
│   │   ├── Major_Rivers.shp             major rivers (lines), used for stream burning and maps
│   │   ├── Streams.shp                  streams (lines), used for stream burning (optional)
│   │   ├── Cities.shp                   towns (points or polygons) with a NAME field (optional, for labels)
│   │   └── tl_2025_48_tabblock.shp      Texas census tabulation blocks with the 2020 count POP20
│   └── Raster_data/
│       ├── guadalupe_dem_10m.tif        10 m DEM of the basin (or DEM_3DEP_10m.tif)
│       ├── NLCD_LandCover_Impervious.tif  NLCD land cover and percent impervious (two bands)
│       └── SoilGrids_Properties_0_5cm.tif clay content, used only if the SoilGrids service fails (optional)
└── Guadalupe_flooding/                  created by Part 1
    ├── Input_data/
    │   ├── Validation/                  place the two USGS STN files here before running Part 1
    │   │   ├── 2025_July_TX_Flood_highWaterMarks.csv
    │   │   └── 2025_July_TX_Flood_peaks_TX.csv
    │   └── ...                          downloads written by Part 1
    ├── Intermediate_data/               grid, routing and criterion rasters (Part 2)
    ├── Output_data/                     Rasters/, Vectors/ and Tables/ (Parts 2 to 5)
    ├── Output_Figures/                  PNG figures, with PDF copies in PDF/
    └── flood_config.json                settings written by Part 1 and read by Parts 2 to 5
```

The raster and vector layers may be in any projected or geographic coordinate system; the notebooks reproject them to NAD83 / UTM zone 14N (EPSG:26914). The land-cover and impervious bands of the NLCD file are detected automatically.

## Supplied by the user

| File | Content | Source |
|---|---|---|
| `guadalupe_dem_10m.tif` | 10 m elevation | USGS 3D Elevation Program (3DEP), public domain |
| `NLCD_LandCover_Impervious.tif` | Land cover and percent impervious surface | USGS Annual National Land Cover Database, https://doi.org/10.5066/P94UXNTS, public domain |
| `tl_2025_48_tabblock.shp` | 2020 census blocks with population | US Census Bureau TIGER/Line, public domain |
| `guadalupe_boundary.shp`, `Major_Rivers.shp`, `Streams.shp`, `Cities.shp` | Basin outline, rivers, streams and towns | Any authoritative source covering the Guadalupe River Basin |
| `2025_July_TX_Flood_highWaterMarks.csv`, `2025_July_TX_Flood_peaks_TX.csv` | High-water marks and peak summaries of the July 2025 flood | USGS Short-Term Network (STN) Flood Event Viewer, event "2025 July TX Flood", exported as CSV; public domain |

## Downloaded by the notebooks

| Data | Service | Licence or terms |
|---|---|---|
| Daily precipitation, 1 to 4 July 2025, 4 km | PRISM Group, Oregon State University (gridMET through OPeNDAP if PRISM is unavailable) | Free use with attribution to the PRISM Group |
| Hydrologic soil groups | USDA NRCS SSURGO through Soil Data Access | Public domain |
| Clay and sand content, 0 to 30 cm | ISRIC SoilGrids 2.0 web coverage service | CC BY 4.0 |
| Building footprints, roads, places | Overture Maps Foundation, latest release (Python package `overturemaps`) | Buildings and transportation: ODbL; places: CDLA Permissive 2.0 |
| Special Flood Hazard Areas | FEMA National Flood Hazard Layer, ArcGIS REST service | Public domain |
| Incorporated places, block groups, tracts | US Census Bureau TIGER/Line 2024 | Public domain |
| American Community Survey 5-year estimates, 2020 to 2024 | US Census Bureau API (`CENSUS_API_KEY` optional) | Public domain |
| County names | US Census Bureau Gazetteer files | Public domain |

Most downloads are cached: a notebook run a second time reads the saved files instead of downloading again. Delete a cached file to refresh it.
