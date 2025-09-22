"""
LinkedIn Profile Discovery Module
Uses ethical methods to find software engineer profiles with significant followings.
"""

import requests
import time
import logging
import re
from typing import List, Dict, Optional
from urllib.parse import quote, urljoin
from bs4 import BeautifulSoup
import pandas as pd
from fake_useragent import UserAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LinkedInProfileFinder:
    def __init__(self):
        """Initialize LinkedIn profile finder."""
        self.session = requests.Session()
        self.ua = UserAgent()
        self.session.headers.update(config.REQUEST_HEADERS)
        self.profiles_data = []
    
    def search_google_for_profiles(self, keywords: List[str], max_results: int = 25) -> List[str]:
        """Use Google search to find LinkedIn profiles."""
        profile_urls = set()
        
        for keyword in keywords:
            try:
                # Create Google search query for LinkedIn profiles
                search_query = f'site:linkedin.com/in/ "{keyword}" software engineer'
                encoded_query = quote(search_query)
                
                google_url = f"https://www.google.com/search?q={encoded_query}&num=10"
                
                logger.info(f"Searching Google for: {search_query}")
                
                # Add random user agent
                headers = config.REQUEST_HEADERS.copy()
                headers['User-Agent'] = self.ua.random
                
                response = self.session.get(google_url, headers=headers)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract LinkedIn profile URLs from search results
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if '/url?q=' in href and 'linkedin.com/in/' in href:
                        # Extract the actual LinkedIn URL
                        match = re.search(r'linkedin\.com/in/([^&/]+)', href)
                        if match:
                            profile_id = match.group(1)
                            profile_url = f"https://linkedin.com/in/{profile_id}"
                            profile_urls.add(profile_url)
                
                # Rate limiting to avoid being blocked
                time.sleep(config.LINKEDIN_CONFIG['search_delay'])
                
                if len(profile_urls) >= max_results:
                    break
                    
            except Exception as e:
                logger.error(f"Error searching for keyword '{keyword}': {e}")
                continue
        
        return list(profile_urls)[:max_results]
    
    def extract_public_profile_info(self, profile_url: str) -> Optional[Dict]:
        """Extract publicly available information from LinkedIn profile."""
        try:
            logger.info(f"Extracting info from: {profile_url}")
            
            # Add random user agent and delay
            headers = config.REQUEST_HEADERS.copy()
            headers['User-Agent'] = self.ua.random
            
            response = self.session.get(profile_url, headers=headers)
            
            # Handle different response codes
            if response.status_code == 404:
                logger.warning(f"Profile not found: {profile_url}")
                return None
            elif response.status_code == 429:
                logger.warning("Rate limited, waiting longer...")
                time.sleep(10)
                return None
            elif response.status_code != 200:
                logger.warning(f"Unexpected status code {response.status_code} for {profile_url}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic profile information
            profile_data = {
                'url': profile_url,
                'platform': 'LinkedIn'
            }
            
            # Try to extract name
            name_selectors = [
                'h1.text-heading-xlarge',
                'h1.top-card-layout__title',
                '.pv-text-details__left-panel h1',
                '.ph5 h1'
            ]
            
            for selector in name_selectors:
                name_element = soup.select_one(selector)
                if name_element:
                    profile_data['name'] = name_element.get_text().strip()
                    break
            
            # Try to extract headline/title
            headline_selectors = [
                '.text-body-medium.break-words',
                '.top-card-layout__headline',
                '.pv-text-details__left-panel .text-body-medium'
            ]
            
            for selector in headline_selectors:
                headline_element = soup.select_one(selector)
                if headline_element:
                    profile_data['headline'] = headline_element.get_text().strip()
                    break
            
            # Try to extract location
            location_selectors = [
                '.text-body-small.inline.t-black--light.break-words',
                '.top-card-layout__first-subline',
                '.pv-text-details__left-panel .text-body-small'
            ]
            
            for selector in location_selectors:
                location_element = soup.select_one(selector)
                if location_element:
                    location_text = location_element.get_text().strip()
                    if any(region in location_text for region in config.PREFERRED_REGIONS):
                        profile_data['location'] = location_text
                    break
            
            # Try to extract follower count (if visible)
            # Note: This is often not visible on public profiles
            follower_patterns = [
                r'(\d+(?:,\d+)*)\s+followers?',
                r'(\d+(?:\.\d+)?[KM]?)\s+followers?'
            ]
            
            page_text = soup.get_text()
            for pattern in follower_patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    follower_text = match.group(1)
                    profile_data['follower_count_text'] = follower_text
                    # Convert to number
                    try:
                        if 'K' in follower_text:
                            profile_data['follower_count'] = int(float(follower_text.replace('K', '')) * 1000)
                        elif 'M' in follower_text:
                            profile_data['follower_count'] = int(float(follower_text.replace('M', '')) * 1000000)
                        else:
                            profile_data['follower_count'] = int(follower_text.replace(',', ''))
                    except:
                        profile_data['follower_count'] = 0
                    break
            
            # Check for software engineering experience indicators
            experience_score = 0
            headline = profile_data.get('headline', '').lower()
            
            for keyword in config.EXPERIENCE_KEYWORDS:
                if keyword.lower() in headline:
                    experience_score += 1
            
            for keyword in config.SEARCH_KEYWORDS[:10]:  # Check first 10 tech keywords
                if keyword.lower() in headline:
                    experience_score += 1
            
            profile_data['experience_score'] = experience_score
            
            # Rate limiting
            time.sleep(config.LINKEDIN_CONFIG['profile_delay'])
            
            return profile_data
            
        except Exception as e:
            logger.error(f"Error extracting profile info from {profile_url}: {e}")
            return None
    
    def search_alternative_sources(self, keywords: List[str]) -> List[Dict]:
        """Search alternative sources for LinkedIn profiles."""
        profiles = []
        
        # Search using DuckDuckGo (less likely to be blocked)
        for keyword in keywords[:5]:  # Limit to avoid rate limiting
            try:
                search_query = f'site:linkedin.com/in/ "{keyword}" software engineer'
                duckduckgo_url = f"https://duckduckgo.com/html/?q={quote(search_query)}"
                
                headers = config.REQUEST_HEADERS.copy()
                headers['User-Agent'] = self.ua.random
                
                response = self.session.get(duckduckgo_url, headers=headers)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract LinkedIn URLs from DuckDuckGo results
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if 'linkedin.com/in/' in href:
                        match = re.search(r'linkedin\.com/in/([^/?&]+)', href)
                        if match:
                            profile_id = match.group(1)
                            profile_url = f"https://linkedin.com/in/{profile_id}"
                            
                            profile_info = self.extract_public_profile_info(profile_url)
                            if profile_info and profile_info.get('name'):
                                profiles.append(profile_info)
                
                time.sleep(3)  # Longer delay for alternative sources
                
            except Exception as e:
                logger.error(f"Error searching alternative sources for '{keyword}': {e}")
                continue
        
        return profiles
    
    def filter_profiles(self, profiles: List[Dict]) -> List[Dict]:
        """Filter profiles based on criteria."""
        filtered_profiles = []
        
        for profile in profiles:
            # Check if we have minimum required information
            if not profile.get('name') or not profile.get('headline'):
                continue
            
            # Check for software engineering experience
            if profile.get('experience_score', 0) < 2:
                continue
            
            # Check follower count if available
            follower_count = profile.get('follower_count', 0)
            if follower_count > 0:
                if (follower_count < config.FOLLOWER_RANGES['linkedin']['min'] or 
                    follower_count > config.FOLLOWER_RANGES['linkedin']['max']):
                    continue
            
            # Check for preferred regions
            location = profile.get('location', '')
            if location and not any(region in location for region in config.PREFERRED_REGIONS):
                continue
            
            # Check for exclusion keywords (overly commercial profiles)
            headline = profile.get('headline', '').lower()
            if any(exclude_word in headline for exclude_word in config.EXCLUDE_KEYWORDS):
                continue
            
            filtered_profiles.append(profile)
        
        return filtered_profiles
    
    def find_profiles(self, max_results: int = 25) -> List[Dict]:
        """Main method to find LinkedIn profiles."""
        logger.info("Starting LinkedIn profile search...")
        
        all_profiles = []
        
        # Method 1: Google search
        try:
            profile_urls = self.search_google_for_profiles(config.SEARCH_KEYWORDS[:10], max_results)
            logger.info(f"Found {len(profile_urls)} profile URLs from Google search")
            
            for url in profile_urls:
                profile_info = self.extract_public_profile_info(url)
                if profile_info and profile_info.get('name'):
                    all_profiles.append(profile_info)
        except Exception as e:
            logger.error(f"Error in Google search method: {e}")
        
        # Method 2: Alternative sources (if we need more results)
        if len(all_profiles) < max_results // 2:
            try:
                alt_profiles = self.search_alternative_sources(config.SEARCH_KEYWORDS[:5])
                all_profiles.extend(alt_profiles)
                logger.info(f"Added {len(alt_profiles)} profiles from alternative sources")
            except Exception as e:
                logger.error(f"Error in alternative search method: {e}")
        
        # Remove duplicates based on URL
        unique_profiles = {}
        for profile in all_profiles:
            url = profile.get('url', '')
            if url and url not in unique_profiles:
                unique_profiles[url] = profile
        
        unique_profiles_list = list(unique_profiles.values())
        logger.info(f"Found {len(unique_profiles_list)} unique profiles")
        
        # Filter profiles
        filtered_profiles = self.filter_profiles(unique_profiles_list)
        logger.info(f"Filtered to {len(filtered_profiles)} qualifying profiles")
        
        return filtered_profiles[:max_results]

def main():
    """Test the LinkedIn scraper."""
    finder = LinkedInProfileFinder()
    profiles = finder.find_profiles(max_results=10)
    
    if profiles:
        df = pd.DataFrame(profiles)
        print(f"\nFound {len(profiles)} LinkedIn profiles:")
        print(df[['name', 'headline', 'location', 'experience_score']].to_string())
        
        # Save to CSV
        df.to_csv('linkedin_profiles.csv', index=False)
        print(f"\nResults saved to linkedin_profiles.csv")
    else:
        print("No profiles found matching the criteria")

if __name__ == "__main__":
    main()
