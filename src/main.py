"""
Main Creator Sourcing Pipeline
Orchestrates the entire process of finding, filtering, and ranking micro-creators.
"""

import os
import sys
import logging
import argparse
from datetime import datetime
from typing import List, Dict, Optional
import pandas as pd
from dotenv import load_dotenv

# Import our modules
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.youtube_scraper import YouTubeCreatorFinder
from src.linkedin_scraper import LinkedInProfileFinder
from src.data_processor import CreatorDataProcessor
from config import config

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('creator_sourcing.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class CreatorSourcingPipeline:
    def __init__(self):
        """Initialize the creator sourcing pipeline."""
        # Load environment variables
        load_dotenv()
        
        self.youtube_finder = None
        self.linkedin_finder = None
        self.data_processor = CreatorDataProcessor()
        
        # Initialize YouTube finder if API key is available
        youtube_api_key = config.YOUTUBE_API_KEY
        if youtube_api_key:
            try:
                self.youtube_finder = YouTubeCreatorFinder(youtube_api_key)
                logger.info("YouTube API initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize YouTube API: {e}")
        else:
            logger.warning("YouTube API key not found. YouTube search will be skipped.")
        
        # Initialize LinkedIn finder
        try:
            self.linkedin_finder = LinkedInProfileFinder()
            logger.info("LinkedIn finder initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize LinkedIn finder: {e}")
    
    def run_youtube_search(self, max_results: int = 25) -> List[Dict]:
        """Run YouTube creator search."""
        if not self.youtube_finder:
            logger.warning("YouTube finder not available")
            return []
        
        try:
            logger.info("Starting YouTube creator search...")
            creators = self.youtube_finder.find_creators(max_results)
            logger.info(f"Found {len(creators)} YouTube creators")
            return creators
        except Exception as e:
            logger.error(f"Error in YouTube search: {e}")
            return []
    
    def run_linkedin_search(self, max_results: int = 25) -> List[Dict]:
        """Run LinkedIn profile search."""
        if not self.linkedin_finder:
            logger.warning("LinkedIn finder not available")
            return []
        
        try:
            logger.info("Starting LinkedIn profile search...")
            profiles = self.linkedin_finder.find_profiles(max_results)
            logger.info(f"Found {len(profiles)} LinkedIn profiles")
            return profiles
        except Exception as e:
            logger.error(f"Error in LinkedIn search: {e}")
            return []
    
    def run_full_pipeline(self, 
                         youtube_results: int = 25, 
                         linkedin_results: int = 25,
                         output_format: str = 'all') -> Dict[str, any]:
        """Run the complete creator sourcing pipeline."""
        start_time = datetime.now()
        logger.info("Starting creator sourcing pipeline...")
        
        results = {
            'start_time': start_time,
            'youtube_creators': [],
            'linkedin_creators': [],
            'processed_creators': [],
            'exported_files': {},
            'summary': {}
        }
        
        # Step 1: YouTube Search
        if self.youtube_finder:
            youtube_creators = self.run_youtube_search(youtube_results)
            results['youtube_creators'] = youtube_creators
        else:
            logger.warning("Skipping YouTube search - API not available")
        
        # Step 2: LinkedIn Search
        if self.linkedin_finder:
            linkedin_creators = self.run_linkedin_search(linkedin_results)
            results['linkedin_creators'] = linkedin_creators
        else:
            logger.warning("Skipping LinkedIn search - finder not available")
        
        # Step 3: Process and combine data
        logger.info("Processing and combining creator data...")
        processed_creators = self.data_processor.process_creators(
            results['youtube_creators'], 
            results['linkedin_creators']
        )
        results['processed_creators'] = processed_creators
        
        # Step 4: Export data
        if processed_creators:
            logger.info("Exporting processed data...")
            exported_files = self.data_processor.export_data(processed_creators, output_format)
            results['exported_files'] = exported_files
        else:
            logger.warning("No creators to export")
        
        # Step 5: Generate summary
        end_time = datetime.now()
        duration = end_time - start_time
        
        summary = {
            'total_runtime_seconds': duration.total_seconds(),
            'youtube_creators_found': len(results['youtube_creators']),
            'linkedin_creators_found': len(results['linkedin_creators']),
            'total_processed_creators': len(processed_creators),
            'top_creators': processed_creators[:5] if processed_creators else [],
            'platform_breakdown': self._get_platform_breakdown(processed_creators),
            'tier_breakdown': self._get_tier_breakdown(processed_creators),
            'category_breakdown': self._get_category_breakdown(processed_creators)
        }
        
        results['summary'] = summary
        results['end_time'] = end_time
        
        logger.info(f"Pipeline completed in {duration.total_seconds():.2f} seconds")
        logger.info(f"Total creators found: {summary['total_processed_creators']}")
        
        return results
    
    def _get_platform_breakdown(self, creators: List[Dict]) -> Dict[str, int]:
        """Get breakdown of creators by platform."""
        breakdown = {}
        for creator in creators:
            platform = creator.get('platform', 'Unknown')
            breakdown[platform] = breakdown.get(platform, 0) + 1
        return breakdown
    
    def _get_tier_breakdown(self, creators: List[Dict]) -> Dict[str, int]:
        """Get breakdown of creators by tier."""
        breakdown = {}
        for creator in creators:
            tier = creator.get('tier', 'Unknown')
            breakdown[tier] = breakdown.get(tier, 0) + 1
        return breakdown
    
    def _get_category_breakdown(self, creators: List[Dict]) -> Dict[str, int]:
        """Get breakdown of creators by content category."""
        breakdown = {}
        for creator in creators:
            categories = creator.get('content_categories', 'General').split(', ')
            for category in categories:
                breakdown[category] = breakdown.get(category, 0) + 1
        return breakdown
    
    def print_summary(self, results: Dict[str, any]):
        """Print a summary of the pipeline results."""
        summary = results['summary']
        
        print("\n" + "="*60)
        print("CREATOR SOURCING PIPELINE SUMMARY")
        print("="*60)
        
        print(f"Runtime: {summary['total_runtime_seconds']:.2f} seconds")
        print(f"Total Creators Found: {summary['total_processed_creators']}")
        print(f"YouTube Creators: {summary['youtube_creators_found']}")
        print(f"LinkedIn Creators: {summary['linkedin_creators_found']}")
        
        print("\nPlatform Breakdown:")
        for platform, count in summary['platform_breakdown'].items():
            print(f"  {platform}: {count}")
        
        print("\nTier Breakdown:")
        for tier, count in summary['tier_breakdown'].items():
            print(f"  {tier}: {count}")
        
        print("\nContent Categories:")
        for category, count in summary['category_breakdown'].items():
            print(f"  {category}: {count}")
        
        if summary['top_creators']:
            print("\nTop 5 Creators:")
            for i, creator in enumerate(summary['top_creators'], 1):
                name = creator.get('name', 'Unknown')
                platform = creator.get('platform', 'Unknown')
                score = creator.get('composite_score', 0)
                followers = creator.get('subscriber_count', creator.get('follower_count', 0))
                print(f"  {i}. {name} ({platform}) - Score: {score:.1f}, Followers: {followers:,}")
        
        if results['exported_files']:
            print("\nExported Files:")
            for format_type, filename in results['exported_files'].items():
                print(f"  {format_type.upper()}: {filename}")
        
        print("="*60)

def main():
    """Main function with command line interface."""
    parser = argparse.ArgumentParser(description='Creator Sourcing Pipeline')
    parser.add_argument('--youtube-results', type=int, default=25, 
                       help='Maximum YouTube creators to find (default: 25)')
    parser.add_argument('--linkedin-results', type=int, default=25,
                       help='Maximum LinkedIn profiles to find (default: 25)')
    parser.add_argument('--output-format', choices=['csv', 'excel', 'json', 'all'], 
                       default='all', help='Output format (default: all)')
    parser.add_argument('--quiet', action='store_true', 
                       help='Suppress detailed logging output')
    
    args = parser.parse_args()
    
    if args.quiet:
        logging.getLogger().setLevel(logging.WARNING)
    
    # Initialize and run pipeline
    pipeline = CreatorSourcingPipeline()
    
    try:
        results = pipeline.run_full_pipeline(
            youtube_results=args.youtube_results,
            linkedin_results=args.linkedin_results,
            output_format=args.output_format
        )
        
        pipeline.print_summary(results)
        
        if results['processed_creators']:
            print(f"\n✅ Successfully found {len(results['processed_creators'])} creators!")
            print("Check the exported files for detailed information.")
        else:
            print("\n❌ No creators found matching the criteria.")
            print("Try adjusting the search parameters or check your API keys.")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}")
        print(f"\n❌ Pipeline failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
