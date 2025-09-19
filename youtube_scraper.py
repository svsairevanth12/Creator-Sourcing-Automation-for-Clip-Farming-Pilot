"""
YouTube Data Collection Module
Uses YouTube Data API v3 to find and analyze tech content creators.
"""

import os
import time
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class YouTubeCreatorFinder:
    def __init__(self, api_key: str):
        """Initialize YouTube API client."""
        if not api_key:
            raise ValueError("YouTube API key is required")
        
        self.youtube = build('youtube', 'v3', developerKey=api_key)
        self.creators_data = []
    
    def search_channels(self, keywords: List[str], max_results: int = 50) -> List[Dict]:
        """Search for YouTube channels based on keywords."""
        all_channels = []
        
        for keyword in keywords:
            try:
                logger.info(f"Searching for channels with keyword: {keyword}")
                
                # Search for channels
                search_response = self.youtube.search().list(
                    q=keyword,
                    part='snippet',
                    type='channel',
                    maxResults=min(max_results, 50),  # API limit is 50
                    order='relevance'
                ).execute()
                
                for item in search_response['items']:
                    channel_data = {
                        'channel_id': item['id']['channelId'],
                        'title': item['snippet']['title'],
                        'description': item['snippet']['description'],
                        'published_at': item['snippet']['publishedAt'],
                        'search_keyword': keyword
                    }
                    all_channels.append(channel_data)
                
                # Rate limiting
                time.sleep(0.1)
                
            except HttpError as e:
                logger.error(f"Error searching for keyword '{keyword}': {e}")
                continue
        
        # Remove duplicates based on channel_id
        unique_channels = {}
        for channel in all_channels:
            channel_id = channel['channel_id']
            if channel_id not in unique_channels:
                unique_channels[channel_id] = channel
        
        return list(unique_channels.values())
    
    def get_channel_statistics(self, channel_ids: List[str]) -> Dict[str, Dict]:
        """Get detailed statistics for channels."""
        channel_stats = {}
        
        # Process in batches of 50 (API limit)
        for i in range(0, len(channel_ids), 50):
            batch_ids = channel_ids[i:i+50]
            
            try:
                response = self.youtube.channels().list(
                    part='statistics,snippet,brandingSettings',
                    id=','.join(batch_ids)
                ).execute()
                
                for item in response['items']:
                    channel_id = item['id']
                    stats = item['statistics']
                    snippet = item['snippet']
                    
                    # Get branding info if available
                    branding = item.get('brandingSettings', {})
                    channel_info = branding.get('channel', {})
                    
                    channel_stats[channel_id] = {
                        'subscriber_count': int(stats.get('subscriberCount', 0)),
                        'video_count': int(stats.get('videoCount', 0)),
                        'view_count': int(stats.get('viewCount', 0)),
                        'country': snippet.get('country', ''),
                        'custom_url': snippet.get('customUrl', ''),
                        'keywords': channel_info.get('keywords', ''),
                        'description': snippet.get('description', '')
                    }
                
                time.sleep(0.1)  # Rate limiting
                
            except HttpError as e:
                logger.error(f"Error getting channel statistics: {e}")
                continue
        
        return channel_stats
    
    def analyze_recent_videos(self, channel_id: str, max_videos: int = 10) -> Dict:
        """Analyze recent videos for engagement metrics."""
        try:
            # Get recent uploads
            channel_response = self.youtube.channels().list(
                part='contentDetails',
                id=channel_id
            ).execute()
            
            if not channel_response['items']:
                return {}
            
            uploads_playlist_id = channel_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
            
            # Get recent videos from uploads playlist
            playlist_response = self.youtube.playlistItems().list(
                part='snippet',
                playlistId=uploads_playlist_id,
                maxResults=max_videos
            ).execute()
            
            video_ids = [item['snippet']['resourceId']['videoId'] for item in playlist_response['items']]
            
            if not video_ids:
                return {}
            
            # Get video statistics
            videos_response = self.youtube.videos().list(
                part='statistics,snippet',
                id=','.join(video_ids)
            ).execute()
            
            total_views = 0
            total_likes = 0
            total_comments = 0
            video_count = len(videos_response['items'])
            recent_upload = None
            
            for video in videos_response['items']:
                stats = video['statistics']
                snippet = video['snippet']
                
                total_views += int(stats.get('viewCount', 0))
                total_likes += int(stats.get('likeCount', 0))
                total_comments += int(stats.get('commentCount', 0))
                
                # Check if this is the most recent video
                published_at = datetime.fromisoformat(snippet['publishedAt'].replace('Z', '+00:00'))
                if not recent_upload or published_at > recent_upload:
                    recent_upload = published_at
            
            avg_views = total_views / video_count if video_count > 0 else 0
            avg_engagement = (total_likes + total_comments) / total_views if total_views > 0 else 0
            
            days_since_upload = (datetime.now(recent_upload.tzinfo) - recent_upload).days if recent_upload else 999
            
            return {
                'avg_views': avg_views,
                'avg_engagement_rate': avg_engagement,
                'total_videos_analyzed': video_count,
                'days_since_last_upload': days_since_upload,
                'last_upload_date': recent_upload.isoformat() if recent_upload else None
            }
            
        except HttpError as e:
            logger.error(f"Error analyzing videos for channel {channel_id}: {e}")
            return {}
    
    def filter_creators(self, channels: List[Dict], channel_stats: Dict[str, Dict]) -> List[Dict]:
        """Filter creators based on criteria."""
        filtered_creators = []
        
        for channel in channels:
            channel_id = channel['channel_id']
            stats = channel_stats.get(channel_id, {})
            
            if not stats:
                continue
            
            subscriber_count = stats['subscriber_count']
            
            # Apply follower count filter
            if (subscriber_count < config.FOLLOWER_RANGES['youtube']['min'] or 
                subscriber_count > config.FOLLOWER_RANGES['youtube']['max']):
                continue
            
            # Check if channel has enough videos
            if stats['video_count'] < config.YOUTUBE_CONFIG['min_video_count']:
                continue
            
            # Analyze recent videos
            video_analysis = self.analyze_recent_videos(channel_id)
            
            if not video_analysis:
                continue
            
            # Check if recently active
            if video_analysis['days_since_last_upload'] > config.YOUTUBE_CONFIG['days_since_last_upload']:
                continue
            
            # Check engagement rate
            engagement_rate = video_analysis['avg_engagement_rate']
            if (engagement_rate < config.ENGAGEMENT_RATE['min'] or 
                engagement_rate > config.ENGAGEMENT_RATE['max']):
                continue
            
            # Check for relevant keywords in description
            description = (channel['description'] + ' ' + stats['description']).lower()
            keyword_matches = sum(1 for keyword in config.CONTENT_KEYWORDS 
                                if keyword.lower() in description)
            
            if keyword_matches < 2:  # Require at least 2 keyword matches
                continue
            
            # Create creator profile
            creator_profile = {
                'platform': 'YouTube',
                'name': channel['title'],
                'channel_id': channel_id,
                'url': f"https://youtube.com/channel/{channel_id}",
                'custom_url': stats.get('custom_url', ''),
                'subscriber_count': subscriber_count,
                'video_count': stats['video_count'],
                'total_views': stats['view_count'],
                'avg_video_views': video_analysis['avg_views'],
                'engagement_rate': engagement_rate,
                'days_since_last_upload': video_analysis['days_since_last_upload'],
                'last_upload_date': video_analysis['last_upload_date'],
                'country': stats.get('country', ''),
                'description': channel['description'][:500],  # Truncate for readability
                'keywords': stats.get('keywords', ''),
                'search_keyword': channel['search_keyword'],
                'keyword_matches': keyword_matches
            }
            
            filtered_creators.append(creator_profile)
        
        return filtered_creators
    
    def find_creators(self, max_results: int = 50) -> List[Dict]:
        """Main method to find and filter YouTube creators."""
        logger.info("Starting YouTube creator search...")
        
        # Search for channels
        channels = self.search_channels(config.SEARCH_KEYWORDS, max_results)
        logger.info(f"Found {len(channels)} channels from search")
        
        if not channels:
            logger.warning("No channels found")
            return []
        
        # Get channel statistics
        channel_ids = [ch['channel_id'] for ch in channels]
        channel_stats = self.get_channel_statistics(channel_ids)
        logger.info(f"Retrieved statistics for {len(channel_stats)} channels")
        
        # Filter creators based on criteria
        filtered_creators = self.filter_creators(channels, channel_stats)
        logger.info(f"Filtered to {len(filtered_creators)} qualifying creators")
        
        # Sort by engagement rate and subscriber count
        filtered_creators.sort(key=lambda x: (x['engagement_rate'], x['subscriber_count']), reverse=True)
        
        return filtered_creators[:max_results]

def main():
    """Test the YouTube scraper."""
    api_key = config.YOUTUBE_API_KEY
    if not api_key:
        print("Please set YOUTUBE_API_KEY in your .env file")
        return
    
    finder = YouTubeCreatorFinder(api_key)
    creators = finder.find_creators(max_results=20)
    
    if creators:
        df = pd.DataFrame(creators)
        print(f"\nFound {len(creators)} YouTube creators:")
        print(df[['name', 'subscriber_count', 'engagement_rate', 'country']].to_string())
        
        # Save to CSV
        df.to_csv('youtube_creators.csv', index=False)
        print(f"\nResults saved to youtube_creators.csv")
    else:
        print("No creators found matching the criteria")

if __name__ == "__main__":
    main()
