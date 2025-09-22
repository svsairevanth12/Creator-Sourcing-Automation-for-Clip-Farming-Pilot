"""
Process and clean YouTube results to create a final CSV for creator outreach.
"""

import pandas as pd
import re

def clean_description(desc):
    """Clean and truncate description."""
    if not desc:
        return ""
    # Remove extra quotes and clean up
    cleaned = re.sub(r'["""]', '"', desc)
    # Truncate to 200 characters
    if len(cleaned) > 200:
        cleaned = cleaned[:200] + "..."
    return cleaned

def categorize_content(description, keywords, name):
    """Categorize content based on description and keywords."""
    # Handle NaN values
    description = str(description) if pd.notna(description) else ""
    keywords = str(keywords) if pd.notna(keywords) else ""
    name = str(name) if pd.notna(name) else ""

    text = (description + " " + keywords + " " + name).lower()
    
    categories = []
    
    if any(word in text for word in ['react', 'vue', 'angular', 'frontend', 'css', 'html', 'javascript']):
        categories.append('Frontend')
    
    if any(word in text for word in ['backend', 'api', 'server', 'database', 'node', 'express']):
        categories.append('Backend')
    
    if any(word in text for word in ['python', 'data science', 'machine learning', 'ai', 'artificial intelligence']):
        categories.append('AI/ML')
    
    if any(word in text for word in ['mobile', 'android', 'ios', 'flutter', 'react native']):
        categories.append('Mobile')
    
    if any(word in text for word in ['devops', 'docker', 'kubernetes', 'aws', 'cloud']):
        categories.append('DevOps')
    
    if any(word in text for word in ['tutorial', 'course', 'learn', 'beginner', 'education']):
        categories.append('Education')
    
    if any(word in text for word in ['full stack', 'fullstack']):
        categories.append('Full Stack')
    
    return ', '.join(categories) if categories else 'General Programming'

def assess_target_fit(row):
    """Assess how well the creator fits our target criteria."""
    score = 0
    
    # Subscriber count (sweet spot 5K-20K)
    subs = row['subscriber_count']
    if 5000 <= subs <= 20000:
        score += 3
    elif 3000 <= subs < 5000 or 20000 < subs <= 30000:
        score += 2
    elif subs > 30000:
        score += 1
    
    # Engagement rate (target 3-7%)
    engagement = row['engagement_rate']
    if 0.03 <= engagement <= 0.07:
        score += 3
    elif 0.02 <= engagement < 0.03 or 0.07 < engagement <= 0.10:
        score += 2
    elif engagement > 0.10:
        score += 1
    
    # Recent activity (within 30 days)
    days_since = row['days_since_last_upload']
    if days_since <= 7:
        score += 3
    elif days_since <= 30:
        score += 2
    elif days_since <= 60:
        score += 1
    
    # Content relevance
    categories = row['content_categories']
    if any(cat in categories for cat in ['Frontend', 'Backend', 'AI/ML', 'Full Stack']):
        score += 2
    if 'Education' in categories:
        score += 1
    
    # Geographic preference (US, UK, EU, etc.)
    country = row.get('country', '')
    if country in ['US', 'GB', 'CA', 'AU', 'DE', 'NL', 'FR']:
        score += 2
    elif country in ['IN', 'PK']:  # Large English-speaking dev communities
        score += 1
    
    return min(score, 10)  # Cap at 10

def main():
    """Process the YouTube results."""
    print("📊 Processing YouTube Creator Results...")
    
    # Load the data
    df = pd.read_csv('youtube_creators_extended.csv')
    
    # Clean and enhance the data
    df['description_clean'] = df['description'].apply(clean_description)
    df['content_categories'] = df.apply(lambda row: categorize_content(
        row['description'], row['keywords'], row['name']), axis=1)
    df['target_fit_score'] = df.apply(assess_target_fit, axis=1)
    
    # Filter for best candidates
    # Priority: Good engagement, reasonable followers, recent activity, relevant content
    best_candidates = df[
        (df['engagement_rate'] >= 0.02) &  # At least 2% engagement
        (df['subscriber_count'] >= 3000) &  # At least 3K subscribers
        (df['subscriber_count'] <= 50000) &  # Not too big
        (df['days_since_last_upload'] <= 60) &  # Active within 60 days
        (df['target_fit_score'] >= 4)  # Good fit score
    ].copy()
    
    # Sort by target fit score and engagement
    best_candidates = best_candidates.sort_values(
        ['target_fit_score', 'engagement_rate'], 
        ascending=[False, False]
    )
    
    # Select columns for final output
    output_columns = [
        'name', 'url', 'subscriber_count', 'engagement_rate', 
        'days_since_last_upload', 'country', 'content_categories',
        'target_fit_score', 'description_clean', 'custom_url'
    ]
    
    final_df = best_candidates[output_columns].copy()
    
    # Rename columns for clarity
    final_df.columns = [
        'Creator Name', 'Channel URL', 'Subscribers', 'Engagement Rate',
        'Days Since Last Upload', 'Country', 'Content Categories',
        'Target Fit Score', 'Description', 'Custom URL'
    ]
    
    # Format engagement rate as percentage
    final_df['Engagement Rate'] = final_df['Engagement Rate'].apply(lambda x: f"{x:.2%}")
    
    # Save to CSV
    output_file = 'youtube_creators_final.csv'
    final_df.to_csv(output_file, index=False)
    
    print(f"✅ Processed results saved to {output_file}")
    print(f"📈 Found {len(final_df)} high-quality creator prospects")
    
    # Display top 10
    print("\n" + "="*80)
    print("TOP 10 YOUTUBE CREATOR PROSPECTS")
    print("="*80)
    
    for i, (_, row) in enumerate(final_df.head(10).iterrows(), 1):
        print(f"{i:2d}. {row['Creator Name']}")
        print(f"    📊 {row['Subscribers']:,} subscribers | {row['Engagement Rate']} engagement")
        print(f"    🌍 {row['Country']} | 📅 {row['Days Since Last Upload']} days ago")
        print(f"    🎯 Fit Score: {row['Target Fit Score']}/10 | 📂 {row['Content Categories']}")
        print(f"    🔗 {row['Channel URL']}")
        print()
    
    # Show statistics
    print("📊 STATISTICS")
    print("-" * 40)
    print(f"Total prospects: {len(final_df)}")
    print(f"Average subscribers: {final_df['Subscribers'].mean():,.0f}")
    print(f"Countries represented: {final_df['Country'].nunique()}")
    
    # Top countries
    country_counts = final_df['Country'].value_counts().head(5)
    print(f"\nTop countries:")
    for country, count in country_counts.items():
        print(f"  {country}: {count}")
    
    # Content categories
    all_categories = []
    for cats in final_df['Content Categories']:
        all_categories.extend([cat.strip() for cat in cats.split(',')])
    
    from collections import Counter
    cat_counts = Counter(all_categories)
    print(f"\nTop content categories:")
    for cat, count in cat_counts.most_common(5):
        print(f"  {cat}: {count}")

if __name__ == "__main__":
    main()
