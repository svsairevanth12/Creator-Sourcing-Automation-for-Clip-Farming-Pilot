"""
Custom YouTube search script to get more creators with broader criteria.
"""

import pandas as pd
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.youtube_scraper import YouTubeCreatorFinder
from config import config

def main():
    """Run YouTube search with broader criteria to get more results."""
    print("🔍 Running YouTube Creator Search...")
    print("=" * 50)
    
    # Initialize the finder
    finder = YouTubeCreatorFinder(config.YOUTUBE_API_KEY)
    
    # Broader search keywords for more results
    broader_keywords = [
        'coding tutorial', 'programming', 'software development',
        'web development', 'javascript', 'python', 'react',
        'coding tips', 'programming tutorial', 'developer',
        'tech tutorial', 'coding channel', 'programming channel',
        'software engineer', 'full stack', 'frontend developer',
        'backend developer', 'coding bootcamp', 'learn to code',
        'programming for beginners', 'coding for beginners',
        'web developer', 'app development', 'mobile development',
        'AI programming', 'machine learning tutorial',
        'data science', 'coding interview', 'leetcode',
        'algorithm tutorial', 'data structures'
    ]
    
    print(f"Searching with {len(broader_keywords)} keywords...")
    
    # Search for channels with broader criteria
    all_channels = []
    for keyword in broader_keywords:
        try:
            print(f"Searching: {keyword}")
            search_response = finder.youtube.search().list(
                q=keyword,
                part='snippet',
                type='channel',
                maxResults=50,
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
        except Exception as e:
            print(f"Error with keyword '{keyword}': {e}")
            continue
    
    # Remove duplicates
    unique_channels = {}
    for channel in all_channels:
        channel_id = channel['channel_id']
        if channel_id not in unique_channels:
            unique_channels[channel_id] = channel
    
    unique_channels_list = list(unique_channels.values())
    print(f"Found {len(unique_channels_list)} unique channels")
    
    # Get channel statistics
    channel_ids = [ch['channel_id'] for ch in unique_channels_list]
    channel_stats = finder.get_channel_statistics(channel_ids)
    print(f"Retrieved statistics for {len(channel_stats)} channels")
    
    # Apply more relaxed filtering
    filtered_creators = []
    for channel in unique_channels_list:
        channel_id = channel['channel_id']
        stats = channel_stats.get(channel_id, {})
        
        if not stats:
            continue
        
        subscriber_count = stats['subscriber_count']
        
        # More relaxed follower count filter (3K to 50K)
        if subscriber_count < 3000 or subscriber_count > 50000:
            continue
        
        # Check if channel has enough videos
        if stats['video_count'] < 5:
            continue
        
        # Analyze recent videos
        video_analysis = finder.analyze_recent_videos(channel_id)
        if not video_analysis:
            continue
        
        # More relaxed activity check (60 days)
        if video_analysis['days_since_last_upload'] > 60:
            continue
        
        # More relaxed engagement rate (1% to 15%)
        engagement_rate = video_analysis['avg_engagement_rate']
        if engagement_rate < 0.01 or engagement_rate > 0.15:
            continue
        
        # Check for relevant keywords in description
        description = (channel['description'] + ' ' + stats['description']).lower()
        tech_keywords = ['programming', 'coding', 'developer', 'software', 'tutorial', 
                        'javascript', 'python', 'react', 'web', 'app', 'tech', 'code']
        keyword_matches = sum(1 for keyword in tech_keywords if keyword in description)
        
        if keyword_matches < 1:  # At least 1 tech keyword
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
            'description': channel['description'][:500],
            'keywords': stats.get('keywords', ''),
            'search_keyword': channel['search_keyword'],
            'keyword_matches': keyword_matches
        }
        
        filtered_creators.append(creator_profile)
    
    # Sort by engagement rate and subscriber count
    filtered_creators.sort(key=lambda x: (x['engagement_rate'], x['subscriber_count']), reverse=True)
    
    print(f"Found {len(filtered_creators)} qualifying creators")
    
    if filtered_creators:
        # Create DataFrame and save to CSV
        df = pd.DataFrame(filtered_creators)
        
        # Display summary
        print("\n" + "=" * 60)
        print("YOUTUBE CREATORS FOUND")
        print("=" * 60)
        
        for i, creator in enumerate(filtered_creators[:10], 1):  # Show top 10
            print(f"{i:2d}. {creator['name']}")
            print(f"    Subscribers: {creator['subscriber_count']:,}")
            print(f"    Engagement: {creator['engagement_rate']:.2%}")
            print(f"    Country: {creator['country']}")
            print(f"    URL: {creator['url']}")
            print()
        
        # Save to CSV
        csv_filename = 'youtube_creators_extended.csv'
        df.to_csv(csv_filename, index=False)
        print(f"✅ Results saved to {csv_filename}")
        
        # Show statistics
        print(f"\nStatistics:")
        print(f"Total creators: {len(filtered_creators)}")
        print(f"Average subscribers: {df['subscriber_count'].mean():,.0f}")
        print(f"Average engagement: {df['engagement_rate'].mean():.2%}")
        
        countries = df['country'].value_counts()
        print(f"\nTop countries:")
        for country, count in countries.head().items():
            if country:
                print(f"  {country}: {count}")
    
    else:
        print("❌ No creators found matching the criteria")

if __name__ == "__main__":
    main()
