"""
Creator Sourcing Automation Package

This package provides tools for finding and analyzing micro-creators
for content marketing campaigns.
"""

__version__ = "1.0.0"
__author__ = "Creator Sourcing Team"
__description__ = "Automated creator sourcing pipeline for clip farming campaigns"

# Import main classes for easy access
from .youtube_scraper import YouTubeCreatorFinder
from .linkedin_scraper import LinkedInProfileFinder
from .data_processor import CreatorDataProcessor

__all__ = [
    'YouTubeCreatorFinder',
    'LinkedInProfileFinder', 
    'CreatorDataProcessor'
]
