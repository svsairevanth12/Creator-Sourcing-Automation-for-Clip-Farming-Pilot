"""
Filter YouTube creators to show only US and EU results.
"""

import pandas as pd

def main():
    """Filter for US and EU creators only."""
    print("🌍 Filtering for US and EU creators only...")
    
    # Load the final results
    df = pd.read_csv('data/youtube_creators_final.csv')
    
    # Define US and EU country codes
    us_eu_countries = [
        'US',  # United States
        'GB',  # United Kingdom
        'DE',  # Germany
        'FR',  # France
        'IT',  # Italy
        'ES',  # Spain
        'NL',  # Netherlands
        'BE',  # Belgium
        'AT',  # Austria
        'SE',  # Sweden
        'DK',  # Denmark
        'NO',  # Norway
        'FI',  # Finland
        'IE',  # Ireland
        'PT',  # Portugal
        'CH',  # Switzerland
        'LU',  # Luxembourg
        'PL',  # Poland
        'CZ',  # Czech Republic
        'HU',  # Hungary
        'SK',  # Slovakia
        'SI',  # Slovenia
        'EE',  # Estonia
        'LV',  # Latvia
        'LT',  # Lithuania
        'HR',  # Croatia
        'BG',  # Bulgaria
        'RO',  # Romania
        'GR',  # Greece
        'CY',  # Cyprus
        'MT',  # Malta
        'CA',  # Canada (North America, English-speaking)
        'AU',  # Australia (English-speaking)
        'NZ'   # New Zealand (English-speaking)
    ]
    
    # Filter for US/EU creators
    us_eu_df = df[df['Country'].isin(us_eu_countries)].copy()
    
    print(f"📊 Original creators: {len(df)}")
    print(f"🎯 US/EU creators: {len(us_eu_df)}")
    
    if len(us_eu_df) == 0:
        print("❌ No US/EU creators found in the current dataset")
        return
    
    # Sort by Target Fit Score and Engagement Rate
    us_eu_df = us_eu_df.sort_values(['Target Fit Score', 'Engagement Rate'], 
                                   ascending=[False, False])
    
    # Save filtered results
    output_file = 'data/youtube_creators_us_eu_only.csv'
    us_eu_df.to_csv(output_file, index=False)
    
    print(f"✅ US/EU creators saved to {output_file}")
    
    # Display results
    print("\n" + "="*80)
    print("US & EU YOUTUBE CREATOR PROSPECTS")
    print("="*80)
    
    for i, (_, row) in enumerate(us_eu_df.iterrows(), 1):
        print(f"{i:2d}. {row['Creator Name']}")
        print(f"    📊 {row['Subscribers']:,} subscribers | {row['Engagement Rate']} engagement")
        print(f"    🌍 {row['Country']} | 📅 {row['Days Since Last Upload']} days ago")
        print(f"    🎯 Fit Score: {row['Target Fit Score']}/10 | 📂 {row['Content Categories']}")
        print(f"    🔗 {row['Channel URL']}")
        if row['Custom URL']:
            print(f"    📺 Custom URL: https://youtube.com/{row['Custom URL']}")
        print()
    
    # Show statistics
    print("📊 US/EU STATISTICS")
    print("-" * 40)
    print(f"Total US/EU prospects: {len(us_eu_df)}")
    if len(us_eu_df) > 0:
        print(f"Average subscribers: {us_eu_df['Subscribers'].mean():,.0f}")
        print(f"Countries represented: {us_eu_df['Country'].nunique()}")
        
        # Country breakdown
        country_counts = us_eu_df['Country'].value_counts()
        print(f"\nCountry breakdown:")
        for country, count in country_counts.items():
            country_names = {
                'US': 'United States',
                'GB': 'United Kingdom', 
                'DE': 'Germany',
                'FR': 'France',
                'IT': 'Italy',
                'ES': 'Spain',
                'NL': 'Netherlands',
                'BE': 'Belgium',
                'AT': 'Austria',
                'SE': 'Sweden',
                'DK': 'Denmark',
                'NO': 'Norway',
                'FI': 'Finland',
                'IE': 'Ireland',
                'PT': 'Portugal',
                'CH': 'Switzerland',
                'CA': 'Canada',
                'AU': 'Australia',
                'NZ': 'New Zealand'
            }
            country_name = country_names.get(country, country)
            print(f"  {country_name} ({country}): {count}")
        
        # Content categories for US/EU
        all_categories = []
        for cats in us_eu_df['Content Categories']:
            all_categories.extend([cat.strip() for cat in str(cats).split(',')])
        
        from collections import Counter
        cat_counts = Counter(all_categories)
        print(f"\nTop content categories:")
        for cat, count in cat_counts.most_common(5):
            if cat != 'nan':
                print(f"  {cat}: {count}")
        
        # Engagement distribution
        high_engagement = len(us_eu_df[us_eu_df['Engagement Rate'].str.rstrip('%').astype(float) >= 7])
        medium_engagement = len(us_eu_df[us_eu_df['Engagement Rate'].str.rstrip('%').astype(float).between(4, 7)])
        
        print(f"\nEngagement distribution:")
        print(f"  High engagement (7%+): {high_engagement}")
        print(f"  Medium engagement (4-7%): {medium_engagement}")
        print(f"  Good engagement (2-4%): {len(us_eu_df) - high_engagement - medium_engagement}")

if __name__ == "__main__":
    main()
