"""
Inneholder klienter for apier
"""

from .ArticleApiClient import ArticleApiClient, ArticleApiInternClient
from .AudioApiInternClient import AudioApiInternClient
from .BrightcoveApiClient import BrightcoveApiClient
from .DraftApiClient import DraftApiInternClient
from .FrontpageInternApiClient import FrontpageInternApiClient
from .ImageApiClient import ImageApiClient, ImageApiInternClient
from .LearningpathInternApiClient import LearningpathInternApiClient
from .TaxonomyClient import TaxonomyApiClient

__all__ = [
    "ArticleApiClient",
    "ArticleApiInternClient",
    "AudioApiInternClient",
    "BrightcoveApiClient",
    "DraftApiInternClient",
    "FrontpageInternApiClient",
    "ImageApiClient",
    "ImageApiInternClient",
    "LearningpathInternApiClient",
    "TaxonomyApiClient",
]
