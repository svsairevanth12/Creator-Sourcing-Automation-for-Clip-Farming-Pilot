"""
Setup script for Creator Sourcing Pipeline
Helps with initial setup and dependency installation.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def install_dependencies():
    """Install required dependencies."""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_environment():
    """Set up environment file."""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if not env_example.exists():
        print("❌ .env.example file not found")
        return False
    
    if env_file.exists():
        print("⚠️  .env file already exists")
        response = input("Do you want to overwrite it? (y/N): ")
        if response.lower() != 'y':
            print("Keeping existing .env file")
            return True
    
    try:
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("📝 Please edit .env file and add your YouTube API key")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def check_api_setup():
    """Check if API keys are configured."""
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found")
        return False
    
    with open(env_file, 'r') as f:
        content = f.read()
    
    if "your_youtube_api_key_here" in content:
        print("⚠️  YouTube API key not configured")
        print("Please edit .env file and add your YouTube API key")
        return False
    
    print("✅ API configuration appears to be set up")
    return True

def test_imports():
    """Test if all required modules can be imported."""
    print("\n🧪 Testing imports...")
    
    required_modules = [
        'requests', 'beautifulsoup4', 'selenium', 'pandas', 
        'google.api_core', 'fake_useragent', 'python-dotenv'
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            if module == 'beautifulsoup4':
                import bs4
            elif module == 'python-dotenv':
                import dotenv
            elif module == 'google.api_core':
                import googleapiclient
            else:
                __import__(module)
            print(f"  ✅ {module}")
        except ImportError:
            print(f"  ❌ {module}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        return False
    
    print("✅ All required modules imported successfully")
    return True

def run_quick_test():
    """Run a quick test of the main components."""
    print("\n🚀 Running quick test...")
    
    try:
        # Test configuration loading
        import config
        print("  ✅ Configuration loaded")
        
        # Test YouTube API (if key is available)
        if config.YOUTUBE_API_KEY and config.YOUTUBE_API_KEY != "your_youtube_api_key_here":
            from youtube_scraper import YouTubeCreatorFinder
            finder = YouTubeCreatorFinder(config.YOUTUBE_API_KEY)
            print("  ✅ YouTube API connection successful")
        else:
            print("  ⚠️  YouTube API key not configured (skipping test)")
        
        # Test LinkedIn finder
        from linkedin_scraper import LinkedInProfileFinder
        linkedin_finder = LinkedInProfileFinder()
        print("  ✅ LinkedIn finder initialized")
        
        # Test data processor
        from data_processor import CreatorDataProcessor
        processor = CreatorDataProcessor()
        print("  ✅ Data processor initialized")
        
        print("✅ Quick test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Quick test failed: {e}")
        return False

def main():
    """Main setup function."""
    print("🔧 Creator Sourcing Pipeline Setup")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Set up environment
    if not setup_environment():
        sys.exit(1)
    
    # Test imports
    if not test_imports():
        print("\n❌ Setup incomplete. Please check the error messages above.")
        sys.exit(1)
    
    # Check API setup
    api_configured = check_api_setup()
    
    # Run quick test
    if api_configured:
        test_success = run_quick_test()
    else:
        print("\n⚠️  Skipping quick test due to missing API configuration")
        test_success = True
    
    # Final summary
    print("\n" + "=" * 40)
    if test_success and api_configured:
        print("🎉 Setup completed successfully!")
        print("\nYou can now run the pipeline:")
        print("  python main.py")
    elif test_success:
        print("⚠️  Setup mostly complete!")
        print("\nNext steps:")
        print("1. Edit .env file and add your YouTube API key")
        print("2. Run: python main.py")
    else:
        print("❌ Setup incomplete. Please resolve the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
