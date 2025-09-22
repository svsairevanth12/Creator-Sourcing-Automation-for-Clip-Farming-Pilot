"""
Configuration file for the creator sourcing pipeline.
Contains search criteria, keywords, and platform-specific settings.
"""

import os
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys (set these in your .env file)
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
LINKEDIN_EMAIL = os.getenv('LINKEDIN_EMAIL')
LINKEDIN_PASSWORD = os.getenv('LINKEDIN_PASSWORD')

# Target criteria
FOLLOWER_RANGES = {
    'youtube': {'min': 5000, 'max': 20000},
    'linkedin': {'min': 10000, 'max': 50000}
}

ENGAGEMENT_RATE = {
    'min': 0.03,  # 3%
    'max': 0.07   # 7%
}

# Search keywords for finding relevant creators
SEARCH_KEYWORDS = [
    # Technical keywords
    'software engineer', 'software developer', 'full stack developer',
    'backend developer', 'frontend developer', 'devops engineer',
    'machine learning engineer', 'data engineer', 'AI engineer',
    
    # Content keywords
    'coding tutorial', 'programming tips', 'debugging', 'code review',
    'software architecture', 'clean code', 'refactoring',
    'developer productivity', 'coding best practices',
    
    # Technology keywords
    'python programming', 'javascript developer', 'react developer',
    'node.js', 'docker', 'kubernetes', 'aws', 'cloud computing',
    'microservices', 'api development', 'database design',
    
    # AI/ML keywords
    'artificial intelligence', 'machine learning', 'deep learning',
    'AI coding', 'chatgpt for developers', 'github copilot',
    'automated testing', 'ci/cd pipeline'
]

# Content type keywords to identify relevant content
CONTENT_KEYWORDS = [
    'tutorial', 'how to', 'coding', 'programming', 'development',
    'tech stack', 'code walkthrough', 'debugging', 'refactor',
    'legacy code', 'productivity', 'developer tools', 'automation',
    'day in the life', 'software engineer', 'coding challenge'
]

# Geographic preferences (for filtering)
PREFERRED_REGIONS = ['US', 'United States', 'UK', 'United Kingdom', 
                    'Canada', 'Germany', 'Netherlands', 'France', 
                    'Australia', 'New Zealand']

# Experience level indicators
EXPERIENCE_KEYWORDS = [
    'senior', 'lead', 'principal', 'staff', 'architect',
    '3+ years', '4+ years', '5+ years', 'experienced',
    'team lead', 'tech lead', 'engineering manager'
]

# Platforms to exclude (overly commercial)
EXCLUDE_KEYWORDS = [
    'sponsored', 'partnership', 'affiliate', 'promotion',
    'brand ambassador', 'influencer marketing', 'paid promotion'
]

# YouTube specific settings
YOUTUBE_CONFIG = {
    'max_results_per_search': 50,
    'video_analysis_limit': 10,  # Number of recent videos to analyze
    'min_video_count': 5,        # Minimum videos to consider active
    'days_since_last_upload': 30  # Maximum days since last upload
}

# LinkedIn specific settings
LINKEDIN_CONFIG = {
    'search_delay': 2,           # Seconds between searches
    'profile_delay': 3,          # Seconds between profile visits
    'max_profiles_per_search': 25,
    'connection_threshold': 500   # Minimum connections to consider
}

# Output settings
OUTPUT_CONFIG = {
    'csv_filename': 'creator_prospects.csv',
    'excel_filename': 'creator_prospects.xlsx',
    'json_filename': 'creator_prospects.json',
    'max_results': 50            # Maximum total results to collect
}

# Headers for web requests
REQUEST_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}
