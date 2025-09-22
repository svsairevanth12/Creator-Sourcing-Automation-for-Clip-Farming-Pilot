# 🎯 Creator Sourcing Pipeline

An automated pipeline to identify and analyze micro-creators (software engineers with 5K-20K followers) for content collaboration. The system searches YouTube and LinkedIn to find credible developer-focused content creators who match specific criteria.

## 📁 Project Structure

```
Creator-Sourcing-Automation/
├── 📁 src/                     # Core source code
├── 📁 config/                  # Configuration files
├── 📁 scripts/                 # Utility scripts
├── 📁 data/                    # Results and datasets
├── 📁 docs/                    # Documentation
├── main.py                     # Main entry point
└── requirements.txt            # Dependencies
```

> 📖 **See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed structure documentation**

## 🎯 Target Personas

1. **Practitioner-Educators**: Developers sharing coding tutorials, debugging tips, and "day in the life" content
2. **Builders-in-Public**: Engineers showcasing AI tools, side projects, and code demos
3. **Community Tech Voices**: Micro-influencers covering engineering culture, dev humor, and pain points

## 📋 Qualification Criteria

- **Follower Range**: 5K-20K (YouTube) / 10K+ (LinkedIn)
- **Engagement Rate**: 3-7%
- **Content Focus**: Software engineering, AI coding, debugging, productivity
- **Activity**: Posted within last 30 days
- **Experience**: 3+ years in software engineering
- **Region**: Preferably US/EU

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project files
cd creator-sourcing-pipeline

# Install dependencies
pip install -r requirements.txt
```

### 2. API Setup

#### YouTube Data API v3 (Required for YouTube search)
1. Go to [Google Cloud Console](https://console.developers.google.com/)
2. Create a new project or select existing one
3. Enable YouTube Data API v3
4. Create credentials (API Key)
5. Copy the API key

#### Environment Configuration
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env file and add your API key
YOUTUBE_API_KEY=your_youtube_api_key_here
```

### 3. Run the Pipeline

```bash
# Run with default settings (25 YouTube + 25 LinkedIn results)
python main.py

# Customize the search
python main.py --youtube-results 50 --linkedin-results 30 --output-format excel

# Quiet mode (less logging)
python main.py --quiet
```

## 📁 Project Structure

```
creator-sourcing-pipeline/
├── main.py                 # Main orchestration script
├── config.py              # Configuration and search criteria
├── youtube_scraper.py     # YouTube Data API integration
├── linkedin_scraper.py    # LinkedIn profile discovery
├── data_processor.py      # Data filtering and analysis
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## 🔧 Configuration

Edit `config.py` to customize:

- **Search Keywords**: Technical and content-related terms
- **Follower Ranges**: Min/max followers for each platform
- **Engagement Rates**: Acceptable engagement rate ranges
- **Geographic Preferences**: Target regions
- **Content Categories**: AI/ML, Frontend, Backend, DevOps, etc.

## 📊 Output Files

The pipeline generates three output formats:

1. **CSV** (`creator_prospects.csv`): Spreadsheet-compatible format
2. **Excel** (`creator_prospects.xlsx`): Multi-sheet workbook with summary
3. **JSON** (`creator_prospects.json`): Machine-readable format

### Output Fields

| Field | Description |
|-------|-------------|
| `rank` | Overall ranking based on composite score |
| `name` | Creator's name/channel name |
| `platform` | YouTube or LinkedIn |
| `url` | Profile/channel URL |
| `tier` | High/Medium/Low based on follower count |
| `quality_score` | 0-100 quality assessment |
| `composite_score` | Overall suitability score |
| `subscriber_count` | YouTube subscribers |
| `follower_count` | LinkedIn followers |
| `engagement_rate` | Calculated engagement percentage |
| `estimated_reach` | Followers × engagement rate |
| `content_categories` | AI/ML, Frontend, Backend, etc. |
| `location` | Geographic location (if available) |
| `description` | Profile/channel description |

## 🔍 How It Works

### YouTube Search Process
1. **Keyword Search**: Uses YouTube Data API to search for channels
2. **Statistics Gathering**: Retrieves subscriber counts, video counts, view counts
3. **Video Analysis**: Analyzes recent videos for engagement metrics
4. **Filtering**: Applies follower count, engagement rate, and activity filters
5. **Scoring**: Calculates quality scores based on multiple factors

### LinkedIn Profile Discovery
1. **Search Engine Discovery**: Uses Google/DuckDuckGo to find public profiles
2. **Profile Extraction**: Extracts publicly available information
3. **Experience Validation**: Looks for software engineering experience indicators
4. **Filtering**: Applies follower count and relevance filters

### Data Processing
1. **Duplicate Detection**: Removes duplicate creators across platforms
2. **Quality Scoring**: Calculates 0-100 quality scores
3. **Categorization**: Assigns content categories and tiers
4. **Ranking**: Sorts by composite suitability score

## ⚖️ Legal and Ethical Considerations

- **YouTube**: Uses official YouTube Data API v3 (fully compliant)
- **LinkedIn**: Only extracts publicly available information
- **Rate Limiting**: Implements delays to respect platform limits
- **Terms of Service**: Designed to comply with platform ToS
- **Data Usage**: For legitimate business outreach purposes only

## 🛠️ Advanced Usage

### Custom Search Keywords
```python
# Edit config.py
SEARCH_KEYWORDS = [
    'your custom keywords',
    'specific technologies',
    'niche topics'
]
```

### Filtering Criteria
```python
# Adjust follower ranges
FOLLOWER_RANGES = {
    'youtube': {'min': 10000, 'max': 50000},
    'linkedin': {'min': 15000, 'max': 100000}
}

# Modify engagement requirements
ENGAGEMENT_RATE = {
    'min': 0.02,  # 2%
    'max': 0.10   # 10%
}
```

### Running Individual Components
```bash
# Test YouTube search only
python youtube_scraper.py

# Test LinkedIn search only
python linkedin_scraper.py

# Test data processing
python data_processor.py
```

## 📈 Quality Scoring Algorithm

The quality score (0-100) considers:

- **Follower Count** (25 points): Sweet spot in target range
- **Engagement Rate** (30 points): Within optimal 3-7% range
- **Content Relevance** (25 points): Keyword matches and experience indicators
- **Activity/Freshness** (20 points): Recent posting activity

## 🚨 Troubleshooting

### Common Issues

**"YouTube API key not found"**
- Ensure `YOUTUBE_API_KEY` is set in your `.env` file
- Verify the API key is valid and has YouTube Data API v3 enabled

**"No creators found"**
- Try broader search keywords in `config.py`
- Adjust follower count ranges
- Check internet connection and API quotas

**"Rate limited"**
- The script includes built-in delays
- If still rate limited, increase delays in `config.py`
- Consider using proxy rotation for large-scale searches

**LinkedIn search returns few results**
- LinkedIn actively blocks automated access
- Results may vary based on geographic location
- Consider manual verification of important profiles

### API Quotas

YouTube Data API v3 has daily quotas:
- **Free tier**: 10,000 units/day
- **Each search**: ~100 units
- **Each channel analysis**: ~50 units
- **Daily capacity**: ~50-100 creators

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and legitimate business use. Please respect platform terms of service and applicable laws.

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the configuration options
3. Test individual components
4. Check API quotas and limits

## 🔄 Example Workflow

```bash
# 1. Set up environment
cp .env.example .env
# Edit .env with your YouTube API key

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the pipeline
python main.py --youtube-results 30 --linkedin-results 20

# 4. Review results
# Check creator_prospects.xlsx for detailed analysis
# Use creator_prospects.csv for further processing
```

## 📋 Sample Output

```
CREATOR SOURCING PIPELINE SUMMARY
============================================================
Runtime: 45.23 seconds
Total Creators Found: 15
YouTube Creators: 12
LinkedIn Creators: 8

Platform Breakdown:
  YouTube: 12
  LinkedIn: 3

Tier Breakdown:
  High: 4
  Medium: 8
  Low: 3

Top 5 Creators:
  1. CodeWithLewis (YouTube) - Score: 87.3, Followers: 18,500
  2. AIEngineerDaily (LinkedIn) - Score: 82.1, Followers: 15,200
  3. DevTutorials (YouTube) - Score: 79.8, Followers: 12,800
  4. TechBuilderJoe (YouTube) - Score: 76.5, Followers: 16,100
  5. MLPractitioner (LinkedIn) - Score: 74.2, Followers: 11,900

Exported Files:
  CSV: creator_prospects.csv
  EXCEL: creator_prospects.xlsx
  JSON: creator_prospects.json
============================================================
```

---

**Note**: This tool is designed for legitimate business outreach and creator discovery. Always respect platform terms of service and applicable privacy laws.
