# Creator Sourcing Automation - Project Structure

## 📁 Directory Structure

```
Creator-Sourcing-Automation/
├── 📁 src/                     # Source code
│   ├── __init__.py
│   ├── main.py                 # Main application logic
│   ├── youtube_scraper.py      # YouTube API integration
│   ├── linkedin_scraper.py     # LinkedIn profile discovery
│   └── data_processor.py       # Data filtering and processing
│
├── 📁 config/                  # Configuration files
│   ├── __init__.py
│   └── config.py               # Application configuration
│
├── 📁 scripts/                 # Utility scripts
│   ├── __init__.py
│   ├── setup.py                # Project setup
│   ├── run_youtube_search.py   # YouTube search runner
│   ├── filter_us_eu_creators.py # Geographic filtering
│   ├── find_working_engineers.py # Working engineer detection
│   └── process_youtube_results.py # Results processing
│
├── 📁 data/                    # Data files and results
│   ├── youtube_creators_final.csv
│   ├── youtube_creators_us_eu_only.csv
│   ├── working_software_engineers.csv
│   └── linked in.xlsx
│
├── 📁 docs/                    # Documentation
│   ├── README.md               # Main documentation
│   ├── PROJECT_STRUCTURE.md    # This file
│   ├── youtube_search_summary.md
│   └── working_engineers_summary.md
│
├── main.py                     # Main entry point
├── requirements.txt            # Python dependencies
└── .env                        # Environment variables (not in git)
```

## 🔧 Core Components

### Source Code (`src/`)
- **main.py**: Main orchestration logic and CLI interface
- **youtube_scraper.py**: YouTube Data API v3 integration for finding creators
- **linkedin_scraper.py**: LinkedIn profile discovery and analysis
- **data_processor.py**: Data filtering, scoring, and export functionality

### Configuration (`config/`)
- **config.py**: Application settings, API keys, search criteria

### Scripts (`scripts/`)
- **setup.py**: Project installation and setup
- **run_youtube_search.py**: Standalone YouTube search execution
- **filter_us_eu_creators.py**: Geographic filtering utility
- **find_working_engineers.py**: Working engineer detection
- **process_youtube_results.py**: Results analysis and processing

### Data (`data/`)
- **youtube_creators_final.csv**: Complete YouTube creator dataset (87 creators)
- **youtube_creators_us_eu_only.csv**: Filtered US/EU creators (26 creators)
- **working_software_engineers.csv**: Working engineers found (2 creators)
- **linked in.xlsx**: LinkedIn data export

### Documentation (`docs/`)
- **README.md**: Main project documentation and usage guide
- **PROJECT_STRUCTURE.md**: This project structure overview
- **youtube_search_summary.md**: YouTube search results analysis
- **working_engineers_summary.md**: Working engineer analysis

## 🚀 Usage

### Quick Start
```bash
# Run the main pipeline
python main.py

# Run specific components
python scripts/run_youtube_search.py
python scripts/filter_us_eu_creators.py
```

### Import as Package
```python
from src import YouTubeCreatorFinder, LinkedInProfileFinder, CreatorDataProcessor

# Initialize components
youtube_finder = YouTubeCreatorFinder(api_key)
processor = CreatorDataProcessor()
```

## 📊 Data Flow

1. **Search** → YouTube/LinkedIn APIs find creators
2. **Filter** → Geographic and criteria filtering
3. **Analyze** → Engagement and quality scoring
4. **Export** → CSV files with complete creator data
5. **Report** → Summary analysis and recommendations

## 🔒 Security

- API keys stored in `.env` file (not committed to git)
- Rate limiting implemented for all API calls
- Ethical scraping practices followed
- No sensitive data in repository

## 🧪 Testing

- Run individual scripts to test components
- Check data output in `data/` directory
- Verify API connections with test calls

## 📈 Results

Current pipeline has successfully identified:
- **87 total YouTube creators** with high engagement
- **26 US/EU creators** ready for outreach
- **2 working engineers** at major tech companies
- **Average engagement rate**: 4.49%
- **Perfect follower range**: 3K-30K subscribers
