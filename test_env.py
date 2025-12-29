#!/usr/bin/env python3
"""Test script to check if .env file is loading correctly"""

import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_env_loading():
    try:
        # Try to load dotenv
        from dotenv import load_dotenv
        print("✓ python-dotenv is available")
        
        # Load .env file
        env_path = os.path.join(os.path.dirname(__file__), '.env')
        load_dotenv(env_path)
        print(f"✓ Loading .env from: {env_path}")
        
        # Check environment variables
        api_url = os.getenv('AMPLIFY_API_URL')
        api_key = os.getenv('AMPLIFY_API_KEY')
        
        print(f"\nEnvironment Variables:")
        print(f"AMPLIFY_API_URL: {api_url}")
        print(f"AMPLIFY_API_KEY: {'SET (length: ' + str(len(api_key)) + ')' if api_key else 'NOT SET'}")
        
        if api_url and api_key:
            print("\n✅ Environment variables loaded successfully!")
            print("The real Amplify API should now be used.")
            
            # Test the client
            from utils.amplify_client import AmplifyAPIClient
            client = AmplifyAPIClient()
            print(f"\nAmplifyAPIClient configuration:")
            print(f"- API URL: {client.api_url}")
            print(f"- Has API Key: {bool(client.api_key)}")
            print(f"- Use Real API: {client.use_real_api}")
            
        else:
            print("\n❌ Environment variables not loaded properly")
            
    except ImportError:
        print("❌ python-dotenv not installed")
        print("\nTo install:")
        print("1. Activate virtual environment: source venv/bin/activate")
        print("2. Install package: pip install python-dotenv")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("Testing Amplify API Environment Configuration")
    print("=" * 50)
    
    success = test_env_loading()
    
    if not success:
        sys.exit(1)