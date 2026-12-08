"""Core methods of the Guadalupe River Basin post-flood risk and exposure framework.

The notebooks in ``notebooks/`` run the full workflow on the project data. This package holds the
same core methods as small, tested functions so that they can be reused, checked and cited
without the data: AHP weighting, criterion scoring, D8 flow routing and travel time, accuracy
metrics, exposure scaling and the social-vulnerability statistics.
"""
from . import ahp, exposure, hydrology, literature, metrics, paths, scoring, social

__all__ = ['ahp', 'exposure', 'hydrology', 'literature', 'metrics', 'paths', 'scoring', 'social']
__version__ = '1.0.0'
