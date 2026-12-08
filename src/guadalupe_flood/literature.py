"""Published AHP flood-hazard weights and the expert judgements used by the two hazard models.

Each published criterion is mapped to the closest criterion of the Kerr County hazard model:

* ``RAIN_MAX``  rainfall, rainfall intensity, total precipitation
* ``HAND``      height above nearest drainage, elevation
* ``FLOWLEN``   distance to river, stream, drainage network or main channel
* ``QVOL``      drainage (river network) density
* ``FACC``      flow accumulation
* ``SLOPE``     slope
* ``HSG``       soil type, infiltration, permeability, curve number
* ``IMPERV``    land use or land cover

Criteria with no counterpart (geology, lithology, TWI, NDVI, curvature) are left out; the
remaining weights keep their ratios, which is all the pairwise matrix uses.
"""
from __future__ import annotations

# Criteria of the Kerr County hazard model, in matrix order, and the part of H each belongs to
KERR_CODES = ['HAND', 'FLOWLEN', 'QVOL', 'RAIN_MAX', 'FACC', 'SLOPE', 'HSG', 'IMPERV']
KERR_COMPONENT = {'HAND': 'fluvial', 'FLOWLEN': 'fluvial', 'QVOL': 'fluvial', 'RAIN_MAX': 'pluvial',
                  'FACC': 'pluvial', 'SLOPE': 'pluvial', 'HSG': 'pluvial', 'IMPERV': 'pluvial'}

STUDIES = {
    'Ouma and Tateishi (2014)': ('10.3390/w6061515', 'Eldoret, Kenya'),
    'Rimba et al. (2017)': ('10.3390/urbansci1010007', 'Okazaki, Japan'),
    'Rincon et al. (2018)': ('10.3390/geosciences8080275', 'Greater Toronto Area, Canada (scenario S4)'),
    'Patrikaki et al. (2018)': ('10.3390/geosciences8020050', 'Mouriki basin, Greece'),
    'Echogdali et al. (2018)': ('10.4236/jwarp.2018.109056', 'El Maleh basin, Morocco'),
    'Vojtek and Vojtekova (2019)': ('10.3390/w11020364', 'Slovakia'),
    'Cabrera and Lee (2019)': ('10.3390/w11112203', 'Davao Oriental, Philippines'),
    'Ogato et al. (2020)': ('10.1016/j.ejrh.2019.100659', 'Ambo, Ethiopia'),
    'Mukhtar et al. (2024)': ('10.3389/fenvs.2024.1337081', 'Hunza-Nagar, Pakistan'),
}

# (study, criterion as published, code here, published weight)
PUBLISHED_WEIGHTS = [
    ('Ouma and Tateishi (2014)', 'Rainfall', 'RAIN_MAX', 0.130),
    ('Ouma and Tateishi (2014)', 'Drainage density', 'QVOL', 0.082),
    ('Ouma and Tateishi (2014)', 'Elevation', 'HAND', 0.071),
    ('Ouma and Tateishi (2014)', 'Slope', 'SLOPE', 0.180),
    ('Ouma and Tateishi (2014)', 'Soil (infiltration)', 'HSG', 0.277),
    ('Ouma and Tateishi (2014)', 'Land use/land cover', 'IMPERV', 0.260),
    ('Rimba et al. (2017)', 'Slope', 'SLOPE', 0.43),
    ('Rimba et al. (2017)', 'Drainage density', 'QVOL', 0.20),
    ('Rimba et al. (2017)', 'Rainfall intensity', 'RAIN_MAX', 0.17),
    ('Rimba et al. (2017)', 'Soil (infiltration rate)', 'HSG', 0.10),
    ('Rimba et al. (2017)', 'Land cover', 'IMPERV', 0.10),
    ('Rincon et al. (2018)', 'Total precipitation', 'RAIN_MAX', 0.36),
    ('Rincon et al. (2018)', 'Distance to streams', 'FLOWLEN', 0.25),
    ('Rincon et al. (2018)', 'Height above nearest drainage', 'HAND', 0.16),
    ('Rincon et al. (2018)', 'Slope', 'SLOPE', 0.14),
    ('Rincon et al. (2018)', 'Curve number', 'HSG', 0.09),
    ('Patrikaki et al. (2018)', 'Elevation', 'HAND', 3.0),
    ('Patrikaki et al. (2018)', 'Distance from drainage network', 'FLOWLEN', 2.5),
    ('Patrikaki et al. (2018)', 'Slope', 'SLOPE', 1.6),
    ('Patrikaki et al. (2018)', 'Flow accumulation', 'FACC', 1.2),
    ('Patrikaki et al. (2018)', 'Land use', 'IMPERV', 0.7),
    ('Patrikaki et al. (2018)', 'Rainfall intensity', 'RAIN_MAX', 0.5),
    ('Echogdali et al. (2018)', 'Flow accumulation', 'FACC', 3.31),
    ('Echogdali et al. (2018)', 'Distance from drainage channel', 'FLOWLEN', 3.08),
    ('Echogdali et al. (2018)', 'Drainage network density', 'QVOL', 1.34),
    ('Echogdali et al. (2018)', 'Land use', 'IMPERV', 1.08),
    ('Echogdali et al. (2018)', 'Slope', 'SLOPE', 0.71),
    ('Vojtek and Vojtekova (2019)', 'Slope', 'SLOPE', 0.35),
    ('Vojtek and Vojtekova (2019)', 'River network density', 'QVOL', 0.24),
    ('Vojtek and Vojtekova (2019)', 'Distance from rivers', 'FLOWLEN', 0.16),
    ('Vojtek and Vojtekova (2019)', 'Flow accumulation', 'FACC', 0.11),
    ('Vojtek and Vojtekova (2019)', 'Elevation', 'HAND', 0.07),
    ('Vojtek and Vojtekova (2019)', 'Curve number', 'HSG', 0.05),
    ('Cabrera and Lee (2019)', 'Rainfall', 'RAIN_MAX', 0.418),
    ('Cabrera and Lee (2019)', 'Slope', 'SLOPE', 0.238),
    ('Cabrera and Lee (2019)', 'Elevation', 'HAND', 0.147),
    ('Cabrera and Lee (2019)', 'Distance to main channel', 'FLOWLEN', 0.095),
    ('Cabrera and Lee (2019)', 'Drainage density', 'QVOL', 0.061),
    ('Cabrera and Lee (2019)', 'Soil type', 'HSG', 0.041),
    ('Ogato et al. (2020)', 'Land use/land cover', 'IMPERV', 0.42),
    ('Ogato et al. (2020)', 'Slope', 'SLOPE', 0.23),
    ('Ogato et al. (2020)', 'Soil type', 'HSG', 0.15),
    ('Ogato et al. (2020)', 'Rainfall', 'RAIN_MAX', 0.10),
    ('Ogato et al. (2020)', 'Drainage density', 'QVOL', 0.06),
    ('Ogato et al. (2020)', 'Elevation', 'HAND', 0.04),
    ('Mukhtar et al. (2024)', 'Rainfall', 'RAIN_MAX', 0.27),
    ('Mukhtar et al. (2024)', 'Distance from rivers', 'FLOWLEN', 0.23),
    ('Mukhtar et al. (2024)', 'Slope', 'SLOPE', 0.16),
    ('Mukhtar et al. (2024)', 'Elevation', 'HAND', 0.13),
    ('Mukhtar et al. (2024)', 'Land use/land cover', 'IMPERV', 0.09),
    ('Mukhtar et al. (2024)', 'Soil type', 'HSG', 0.03),
]

# Basin-wide screening index: expert pairwise judgements (row criterion versus column criterion)
BASIN_CODES = ['HAND', 'RAIN', 'FTIME', 'TWI', 'SLOPE', 'IMPERV', 'CLAY']
BASIN_PAIRWISE = {
    ('HAND', 'RAIN'): 2, ('HAND', 'FTIME'): 2, ('HAND', 'TWI'): 3, ('HAND', 'SLOPE'): 4,
    ('HAND', 'IMPERV'): 5, ('HAND', 'CLAY'): 6,
    ('RAIN', 'FTIME'): 1, ('RAIN', 'TWI'): 2, ('RAIN', 'SLOPE'): 3, ('RAIN', 'IMPERV'): 3, ('RAIN', 'CLAY'): 4,
    ('FTIME', 'TWI'): 2, ('FTIME', 'SLOPE'): 3, ('FTIME', 'IMPERV'): 3, ('FTIME', 'CLAY'): 4,
    ('TWI', 'SLOPE'): 2, ('TWI', 'IMPERV'): 2, ('TWI', 'CLAY'): 3,
    ('SLOPE', 'IMPERV'): 1, ('SLOPE', 'CLAY'): 2,
    ('IMPERV', 'CLAY'): 2,
}
