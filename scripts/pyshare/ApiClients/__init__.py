"""
Inneholder klienter for apier
"""
from .ArticleApiClient import ArticleApiClient, ArticleApiInternClient
from .ArticleConverterClient import ArticleConverterClient, ArticleConverterInternClient
from .TaxonomyClient import TaxonomyApiClient
from .LearningpathInternApiClient import LearningpathInternApiClient
from .ImageApiClient import ImageApiClient
from .ImageApiInternClient import ImageApiInternClient
from .AudioApiInternClient import AudioApiInternClient
from .DraftApiClient import DraftApiInternClient
from .FrontpageInternApiClient import FrontpageInternApiClient
from .BrightcoveApiClient import BrightcoveApiClient

__all__ = ["ArticleApiClient",
           "ArticleApiInternClient",
           "ArticleConverterClient",
           "ArticleConverterInternClient",
           "TaxonomyApiClient",
           "LearningpathInternApiClient",
           "ImageApiInternClient",
           "ImageApiClient",
           "AudioApiInternClient",
           "DraftApiInternClient",
           "ArticleImportInternClient",
           "FrontpageInternApiClient",
           "BrightcoveApiClient"]
