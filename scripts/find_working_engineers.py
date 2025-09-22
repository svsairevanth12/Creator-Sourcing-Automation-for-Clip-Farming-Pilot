"""
Find YouTube creators who are actually working software engineers at companies.
Focus on practitioner-educators who have day jobs and create content.
"""

import pandas as pd
from youtube_scraper import YouTubeCreatorFinder
import config
import time
import re

def extract_company_indicators(description, title, keywords):
    """Extract indicators that someone works at a company."""
    text = (str(description) + " " + str(title) + " " + str(keywords)).lower()
    
    # Company indicators
    company_patterns = [
        r'software engineer at (\w+)',
        r'developer at (\w+)',
        r'works at (\w+)',
        r'engineer at (\w+)',
        r'@(\w+) engineer',
        r'(\w+) software engineer',
        r'senior engineer at (\w+)',
        r'lead developer at (\w+)',
        r'full stack developer at (\w+)',
        r'frontend engineer at (\w+)',
        r'backend engineer at (\w+)',
    ]
    
    # Known tech companies
    tech_companies = [
        'google', 'microsoft', 'amazon', 'meta', 'facebook', 'apple', 'netflix',
        'uber', 'airbnb', 'spotify', 'stripe', 'shopify', 'slack', 'zoom',
        'salesforce', 'oracle', 'adobe', 'nvidia', 'intel', 'ibm', 'twitter',
        'linkedin', 'github', 'gitlab', 'atlassian', 'dropbox', 'pinterest',
        'reddit', 'discord', 'twitch', 'paypal', 'square', 'coinbase',
        'databricks', 'snowflake', 'mongodb', 'elastic', 'docker', 'kubernetes',
        'aws', 'azure', 'gcp', 'vercel', 'netlify', 'heroku', 'digitalocean'
    ]
    
    # Job title indicators
    job_titles = [
        'software engineer', 'senior engineer', 'staff engineer', 'principal engineer',
        'lead developer', 'senior developer', 'full stack developer', 'frontend developer',
        'backend developer', 'devops engineer', 'site reliability engineer', 'sre',
        'machine learning engineer', 'data engineer', 'platform engineer',
        'engineering manager', 'tech lead', 'architect'
    ]
    
    indicators = {
        'has_company': False,
        'has_job_title': False,
        'company_mentions': [],
        'job_titles_found': [],
        'experience_level': 0
    }
    
    # Check for company mentions
    for company in tech_companies:
        if company in text:
            indicators['has_company'] = True
            indicators['company_mentions'].append(company)
    
    # Check for job titles
    for title in job_titles:
        if title in text:
            indicators['has_job_title'] = True
            indicators['job_titles_found'].append(title)
    
    # Experience level indicators
    experience_keywords = ['senior', 'lead', 'principal', 'staff', 'architect', 'manager']
    for keyword in experience_keywords:
        if keyword in text:
            indicators['experience_level'] += 1
    
    return indicators

def search_working_engineers():
    """Search for YouTube creators who are working engineers."""
    print("🔍 Searching for Working Software Engineers on YouTube...")
    
    finder = YouTubeCreatorFinder(config.YOUTUBE_API_KEY)
    
    # More specific keywords for working engineers
    working_engineer_keywords = [
        'software engineer at',
        'developer at google',
        'engineer at microsoft',
        'working at amazon',
        'day in the life software engineer',
        'software engineer vlog',
        'tech worker',
        'coding at work',
        'software engineer career',
        'programming job',
        'tech industry',
        'silicon valley engineer',
        'faang engineer',
        'big tech engineer',
        'startup engineer',
        'remote software engineer',
        'senior software engineer',
        'full stack engineer',
        'backend engineer at',
        'frontend engineer at',
        'devops engineer at',
        'machine learning engineer at',
        'data engineer at',
        'platform engineer',
        'site reliability engineer',
        'engineering manager',
        'tech lead',
        'software architect',
        'principal engineer',
        'staff engineer'
    ]
    
    all_channels = []
    
    for keyword in working_engineer_keywords:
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
            
            time.sleep(0.2)  # Rate limiting
            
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
    
    # Filter for working engineers
    working_engineers = []
    
    for channel in unique_channels_list:
        channel_id = channel['channel_id']
        stats = channel_stats.get(channel_id, {})
        
        if not stats:
            continue
        
        subscriber_count = stats['subscriber_count']
        
        # Broader follower range for working engineers (they might have smaller audiences)
        if subscriber_count < 1000 or subscriber_count > 100000:
            continue
        
        # Check if channel has some videos
        if stats['video_count'] < 3:
            continue
        
        # Analyze recent videos
        video_analysis = finder.analyze_recent_videos(channel_id)
        if not video_analysis:
            continue
        
        # More relaxed activity check (90 days for working people)
        if video_analysis['days_since_last_upload'] > 90:
            continue
        
        # Check for working engineer indicators
        indicators = extract_company_indicators(
            channel['description'], 
            channel['title'], 
            stats.get('keywords', '')
        )
        
        # Must have either company mention or job title
        if not (indicators['has_company'] or indicators['has_job_title']):
            continue
        
        # Calculate working engineer score
        working_score = 0
        if indicators['has_company']:
            working_score += 3
        if indicators['has_job_title']:
            working_score += 2
        if indicators['experience_level'] > 0:
            working_score += indicators['experience_level']
        
        # Must have minimum working score
        if working_score < 2:
            continue
        
        # Check for US/EU location
        country = stats.get('country', '')
        us_eu_countries = ['US', 'GB', 'DE', 'FR', 'IT', 'ES', 'NL', 'BE', 'AT', 
                          'SE', 'DK', 'NO', 'FI', 'IE', 'PT', 'CH', 'CA', 'AU']
        
        if country not in us_eu_countries:
            continue
        
        # Create working engineer profile
        engineer_profile = {
            'platform': 'YouTube',
            'name': channel['title'],
            'channel_id': channel_id,
            'url': f"https://youtube.com/channel/{channel_id}",
            'custom_url': stats.get('custom_url', ''),
            'subscriber_count': subscriber_count,
            'video_count': stats['video_count'],
            'total_views': stats['view_count'],
            'avg_video_views': video_analysis['avg_views'],
            'engagement_rate': video_analysis['avg_engagement_rate'],
            'days_since_last_upload': video_analysis['days_since_last_upload'],
            'last_upload_date': video_analysis['last_upload_date'],
            'country': country,
            'description': channel['description'][:300],
            'keywords': stats.get('keywords', ''),
            'search_keyword': channel['search_keyword'],
            'working_score': working_score,
            'company_mentions': ', '.join(indicators['company_mentions']),
            'job_titles': ', '.join(indicators['job_titles_found']),
            'experience_level': indicators['experience_level']
        }
        
        working_engineers.append(engineer_profile)
    
    # Sort by working score and engagement
    working_engineers.sort(key=lambda x: (x['working_score'], x['engagement_rate']), reverse=True)
    
    return working_engineers

def main():
    """Main function to find working engineers."""
    working_engineers = search_working_engineers()
    
    print(f"Found {len(working_engineers)} working software engineers")
    
    if working_engineers:
        # Create DataFrame
        df = pd.DataFrame(working_engineers)
        
        # Save to CSV
        csv_filename = 'working_software_engineers.csv'
        df.to_csv(csv_filename, index=False)
        
        print(f"✅ Results saved to {csv_filename}")
        
        # Display top results
        print("\n" + "="*80)
        print("WORKING SOFTWARE ENGINEERS ON YOUTUBE")
        print("="*80)
        
        for i, engineer in enumerate(working_engineers[:15], 1):
            print(f"{i:2d}. {engineer['name']}")
            print(f"    📊 {engineer['subscriber_count']:,} subscribers | {engineer['engagement_rate']:.2%} engagement")
            print(f"    🌍 {engineer['country']} | 📅 {engineer['days_since_last_upload']} days ago")
            print(f"    💼 Working Score: {engineer['working_score']}/10")
            if engineer['company_mentions']:
                print(f"    🏢 Companies: {engineer['company_mentions']}")
            if engineer['job_titles']:
                print(f"    👨‍💻 Titles: {engineer['job_titles']}")
            print(f"    🔗 {engineer['url']}")
            print()
        
        # Statistics
        print("📊 STATISTICS")
        print("-" * 40)
        print(f"Total working engineers: {len(working_engineers)}")
        print(f"Average subscribers: {df['subscriber_count'].mean():,.0f}")
        print(f"Average working score: {df['working_score'].mean():.1f}")
        
        # Country breakdown
        country_counts = df['country'].value_counts()
        print(f"\nCountries:")
        for country, count in country_counts.items():
            print(f"  {country}: {count}")
        
        # Company mentions
        all_companies = []
        for companies in df['company_mentions']:
            if companies:
                all_companies.extend([c.strip() for c in companies.split(',')])
        
        if all_companies:
            from collections import Counter
            company_counts = Counter(all_companies)
            print(f"\nTop companies mentioned:")
            for company, count in company_counts.most_common(10):
                print(f"  {company}: {count}")
    
    else:
        print("❌ No working software engineers found")

if __name__ == "__main__":
    main()
