"""
Data Processing and Filtering Module
Combines and processes data from YouTube and LinkedIn sources.
"""

import pandas as pd
import numpy as np
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import re
import json
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CreatorDataProcessor:
    def __init__(self):
        """Initialize the data processor."""
        self.processed_data = []
        self.quality_scores = {}
    
    def calculate_quality_score(self, creator: Dict) -> float:
        """Calculate a quality score for each creator based on multiple factors."""
        score = 0.0
        max_score = 100.0
        
        # Follower count score (0-25 points)
        platform = creator.get('platform', '').lower()
        follower_count = creator.get('subscriber_count', creator.get('follower_count', 0))
        
        if platform == 'youtube':
            min_followers = config.FOLLOWER_RANGES['youtube']['min']
            max_followers = config.FOLLOWER_RANGES['youtube']['max']
        else:  # LinkedIn
            min_followers = config.FOLLOWER_RANGES['linkedin']['min']
            max_followers = config.FOLLOWER_RANGES['linkedin']['max']
        
        if follower_count >= min_followers:
            # Sweet spot is around the middle of the range
            optimal_followers = (min_followers + max_followers) / 2
            if follower_count <= optimal_followers:
                score += 25 * (follower_count / optimal_followers)
            else:
                # Diminishing returns for very high follower counts
                excess_ratio = (follower_count - optimal_followers) / (max_followers - optimal_followers)
                score += 25 * (1 - 0.3 * excess_ratio)
        
        # Engagement rate score (0-30 points)
        engagement_rate = creator.get('engagement_rate', 0)
        if engagement_rate > 0:
            min_engagement = config.ENGAGEMENT_RATE['min']
            max_engagement = config.ENGAGEMENT_RATE['max']
            
            if min_engagement <= engagement_rate <= max_engagement:
                # Perfect engagement range
                score += 30
            elif engagement_rate > max_engagement:
                # Too high might indicate fake engagement
                score += 20
            else:
                # Below minimum but still some engagement
                score += 15 * (engagement_rate / min_engagement)
        
        # Content relevance score (0-25 points)
        relevance_score = 0
        
        # Check description/headline for relevant keywords
        text_content = (
            creator.get('description', '') + ' ' + 
            creator.get('headline', '') + ' ' +
            creator.get('keywords', '')
        ).lower()
        
        keyword_matches = 0
        for keyword in config.CONTENT_KEYWORDS:
            if keyword.lower() in text_content:
                keyword_matches += 1
        
        relevance_score += min(15, keyword_matches * 2)  # Up to 15 points for keywords
        
        # Experience indicators
        experience_score = creator.get('experience_score', 0)
        relevance_score += min(10, experience_score * 2)  # Up to 10 points for experience
        
        score += relevance_score
        
        # Activity/freshness score (0-20 points)
        activity_score = 0
        
        if platform == 'youtube':
            days_since_upload = creator.get('days_since_last_upload', 999)
            if days_since_upload <= 7:
                activity_score = 20
            elif days_since_upload <= 14:
                activity_score = 15
            elif days_since_upload <= 30:
                activity_score = 10
            else:
                activity_score = 5
        else:  # LinkedIn
            # For LinkedIn, we give a base activity score since we can't easily check recent posts
            activity_score = 15
        
        score += activity_score
        
        # Normalize to 0-100 scale
        return min(100.0, score)
    
    def detect_duplicates(self, creators: List[Dict]) -> List[Dict]:
        """Detect and remove duplicate creators across platforms."""
        unique_creators = []
        seen_names = set()
        seen_channels = set()
        
        # Sort by quality score (highest first) to keep the best version of duplicates
        creators_with_scores = []
        for creator in creators:
            quality_score = self.calculate_quality_score(creator)
            creator['quality_score'] = quality_score
            creators_with_scores.append(creator)
        
        creators_with_scores.sort(key=lambda x: x['quality_score'], reverse=True)
        
        for creator in creators_with_scores:
            name = creator.get('name', '').lower().strip()
            channel_id = creator.get('channel_id', creator.get('url', ''))
            
            # Skip if we've seen this name or channel before
            if name in seen_names or channel_id in seen_channels:
                logger.info(f"Skipping duplicate: {creator.get('name', 'Unknown')}")
                continue
            
            # Check for similar names (fuzzy matching)
            is_duplicate = False
            for seen_name in seen_names:
                if self._names_are_similar(name, seen_name):
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_names.add(name)
                seen_channels.add(channel_id)
                unique_creators.append(creator)
        
        logger.info(f"Removed {len(creators) - len(unique_creators)} duplicates")
        return unique_creators
    
    def _names_are_similar(self, name1: str, name2: str, threshold: float = 0.8) -> bool:
        """Check if two names are similar (simple similarity check)."""
        if not name1 or not name2:
            return False
        
        # Remove common words and normalize
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        
        def normalize_name(name):
            words = re.findall(r'\w+', name.lower())
            return ' '.join(word for word in words if word not in common_words)
        
        norm_name1 = normalize_name(name1)
        norm_name2 = normalize_name(name2)
        
        # Simple similarity check
        if norm_name1 == norm_name2:
            return True
        
        # Check if one name is contained in the other
        if norm_name1 in norm_name2 or norm_name2 in norm_name1:
            return True
        
        return False
    
    def enrich_creator_data(self, creators: List[Dict]) -> List[Dict]:
        """Enrich creator data with additional computed fields."""
        enriched_creators = []
        
        for creator in creators:
            enriched = creator.copy()
            
            # Add quality score
            enriched['quality_score'] = self.calculate_quality_score(creator)
            
            # Add tier classification
            follower_count = creator.get('subscriber_count', creator.get('follower_count', 0))
            if follower_count >= 15000:
                enriched['tier'] = 'High'
            elif follower_count >= 10000:
                enriched['tier'] = 'Medium'
            else:
                enriched['tier'] = 'Low'
            
            # Add engagement tier
            engagement_rate = creator.get('engagement_rate', 0)
            if engagement_rate >= 0.05:  # 5%
                enriched['engagement_tier'] = 'High'
            elif engagement_rate >= 0.03:  # 3%
                enriched['engagement_tier'] = 'Medium'
            else:
                enriched['engagement_tier'] = 'Low'
            
            # Add content category based on keywords
            text_content = (
                creator.get('description', '') + ' ' + 
                creator.get('headline', '') + ' ' +
                creator.get('keywords', '')
            ).lower()
            
            categories = []
            if any(word in text_content for word in ['ai', 'artificial intelligence', 'machine learning', 'ml']):
                categories.append('AI/ML')
            if any(word in text_content for word in ['frontend', 'react', 'vue', 'angular', 'javascript']):
                categories.append('Frontend')
            if any(word in text_content for word in ['backend', 'api', 'server', 'database']):
                categories.append('Backend')
            if any(word in text_content for word in ['devops', 'docker', 'kubernetes', 'aws', 'cloud']):
                categories.append('DevOps')
            if any(word in text_content for word in ['mobile', 'ios', 'android', 'flutter', 'react native']):
                categories.append('Mobile')
            if any(word in text_content for word in ['tutorial', 'education', 'teaching', 'course']):
                categories.append('Education')
            
            enriched['content_categories'] = ', '.join(categories) if categories else 'General'
            
            # Add estimated reach (follower_count * engagement_rate)
            if follower_count > 0 and engagement_rate > 0:
                enriched['estimated_reach'] = int(follower_count * engagement_rate)
            else:
                enriched['estimated_reach'] = 0
            
            enriched_creators.append(enriched)
        
        return enriched_creators
    
    def rank_creators(self, creators: List[Dict]) -> List[Dict]:
        """Rank creators by overall suitability for the campaign."""
        # Calculate composite score
        for creator in creators:
            quality_score = creator.get('quality_score', 0)
            follower_count = creator.get('subscriber_count', creator.get('follower_count', 0))
            engagement_rate = creator.get('engagement_rate', 0)
            
            # Composite score weighs quality, engagement, and reach
            composite_score = (
                quality_score * 0.4 +  # 40% quality
                min(100, (engagement_rate * 1000)) * 0.3 +  # 30% engagement (normalized)
                min(100, (follower_count / 200)) * 0.3  # 30% reach (normalized)
            )
            
            creator['composite_score'] = composite_score
        
        # Sort by composite score
        ranked_creators = sorted(creators, key=lambda x: x.get('composite_score', 0), reverse=True)
        
        # Add rank
        for i, creator in enumerate(ranked_creators, 1):
            creator['rank'] = i
        
        return ranked_creators
    
    def process_creators(self, youtube_creators: List[Dict], linkedin_creators: List[Dict]) -> List[Dict]:
        """Main processing method that combines and processes all creator data."""
        logger.info("Starting creator data processing...")
        
        # Combine all creators
        all_creators = youtube_creators + linkedin_creators
        logger.info(f"Total creators before processing: {len(all_creators)}")
        
        if not all_creators:
            logger.warning("No creators to process")
            return []
        
        # Remove duplicates
        unique_creators = self.detect_duplicates(all_creators)
        
        # Enrich data
        enriched_creators = self.enrich_creator_data(unique_creators)
        
        # Rank creators
        ranked_creators = self.rank_creators(enriched_creators)
        
        logger.info(f"Final processed creators: {len(ranked_creators)}")
        
        return ranked_creators
    
    def export_data(self, creators: List[Dict], output_format: str = 'all') -> Dict[str, str]:
        """Export processed data to various formats."""
        if not creators:
            logger.warning("No data to export")
            return {}
        
        df = pd.DataFrame(creators)
        
        # Select and order columns for export
        export_columns = [
            'rank', 'name', 'platform', 'url', 'tier', 'quality_score', 'composite_score',
            'subscriber_count', 'follower_count', 'engagement_rate', 'engagement_tier',
            'estimated_reach', 'content_categories', 'location', 'country',
            'description', 'headline', 'last_upload_date', 'days_since_last_upload'
        ]
        
        # Only include columns that exist in the dataframe
        available_columns = [col for col in export_columns if col in df.columns]
        export_df = df[available_columns]
        
        exported_files = {}
        
        if output_format in ['csv', 'all']:
            csv_file = config.OUTPUT_CONFIG['csv_filename']
            export_df.to_csv(csv_file, index=False)
            exported_files['csv'] = csv_file
            logger.info(f"Data exported to {csv_file}")
        
        if output_format in ['excel', 'all']:
            excel_file = config.OUTPUT_CONFIG['excel_filename']
            with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
                export_df.to_excel(writer, sheet_name='Creators', index=False)
                
                # Add summary sheet
                summary_data = {
                    'Metric': ['Total Creators', 'YouTube Creators', 'LinkedIn Creators', 
                              'High Tier', 'Medium Tier', 'Low Tier',
                              'High Engagement', 'Medium Engagement', 'Low Engagement'],
                    'Count': [
                        len(creators),
                        len([c for c in creators if c.get('platform') == 'YouTube']),
                        len([c for c in creators if c.get('platform') == 'LinkedIn']),
                        len([c for c in creators if c.get('tier') == 'High']),
                        len([c for c in creators if c.get('tier') == 'Medium']),
                        len([c for c in creators if c.get('tier') == 'Low']),
                        len([c for c in creators if c.get('engagement_tier') == 'High']),
                        len([c for c in creators if c.get('engagement_tier') == 'Medium']),
                        len([c for c in creators if c.get('engagement_tier') == 'Low'])
                    ]
                }
                pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            
            exported_files['excel'] = excel_file
            logger.info(f"Data exported to {excel_file}")
        
        if output_format in ['json', 'all']:
            json_file = config.OUTPUT_CONFIG['json_filename']
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(creators, f, indent=2, ensure_ascii=False, default=str)
            exported_files['json'] = json_file
            logger.info(f"Data exported to {json_file}")
        
        return exported_files

def main():
    """Test the data processor."""
    # This would normally be called with real data from the scrapers
    processor = CreatorDataProcessor()
    
    # Mock data for testing
    mock_creators = [
        {
            'name': 'Test Creator 1',
            'platform': 'YouTube',
            'subscriber_count': 15000,
            'engagement_rate': 0.045,
            'description': 'Software engineer sharing coding tutorials and AI tips',
            'days_since_last_upload': 5
        },
        {
            'name': 'Test Creator 2',
            'platform': 'LinkedIn',
            'follower_count': 12000,
            'headline': 'Senior Software Engineer | AI Enthusiast | Building in Public',
            'experience_score': 3
        }
    ]
    
    processed = processor.process_creators(mock_creators, [])
    files = processor.export_data(processed)
    
    print(f"Processed {len(processed)} creators")
    print(f"Exported to: {list(files.values())}")

if __name__ == "__main__":
    main()
