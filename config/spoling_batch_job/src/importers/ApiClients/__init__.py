"""
Inneholder klienter for apier
"""
from .ArticleApiClient import ArticleApiClient, ArticleApiInternClient
from .MigrationApiClient import MigrationApiClient
from .TaxonomyClient import TaxonomyApiClient
from .LearningpathInternApiClient import LearningpathInternApiClient
from .ArticleImportClient import ArticleImportInternClient

__all__ = ["MigrationApiClient",
           "TaxonomyApiClient",
           "LearningpathInternApiClient",
           "ArticleImportInternClient"]
 
