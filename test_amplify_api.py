#!/usr/bin/env python3
"""Test script to debug Amplify API connection"""

import os
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_api_connection():
    # Use the same logic as the updated AmplifyAPIClient
    base_url = os.getenv('AMPLIFY_BASE_URL', 'https://prod-api.vanderbilt.ai')
    api_key = os.getenv('AMPLIFY_API_KEY') or os.getenv('AMPLIFY_TOKEN')
    
    print("🔍 Testing Amplify API Connection")
    print("=" * 50)
    print(f"Base URL: {base_url}")
    print(f"API Key: {api_key[:20]}..." if api_key else "None")
    print()
    
    if not api_key:
        print("❌ Missing API key in .env file")
        print("  Add AMPLIFY_API_KEY or AMPLIFY_TOKEN to your .env file")
        return False
    
    # Test 1: Check available models endpoint
    print("Test 1: Testing /available_models endpoint...")
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(f"{base_url}/available_models", headers=headers, timeout=30)
        print(f"GET /available_models Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Available models endpoint working!")
            models = response.json()
            print(f"Models response: {models}")
        else:
            print(f"Response: {response.text[:200]}")
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False
    
    # Test 2: POST to chat endpoint with proper payload
    print("\nTest 2: Testing /chat endpoint with proper payload...")
    
    # Use the same payload structure as the updated AmplifyAPIClient
    chat_payload = {
        "data": {
            "temperature": 0.7,
            "max_tokens": 1200,
            "dataSources": [],
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful bioinformatics assistant."
                },
                {
                    "role": "user", 
                    "content": "Hello, can you help with spatial transcriptomics analysis?"
                }
            ],
            "options": {
                "ragOnly": False,
                "skipRag": False,
                "model": {"id": "gpt-4o"},
                "prompt": "Hello, can you help with spatial transcriptomics analysis?",
                "assistantId": ""
            }
        }
    }
    
    try:
        response = requests.post(f"{base_url}/chat", json=chat_payload, headers=headers, timeout=30)
        print(f"POST Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ API call successful!")
            result = response.json()
            print(f"Response: {result}")
            return True
        elif response.status_code == 403:
            print("❌ 403 Forbidden - Possible issues:")
            print("  - Invalid API key")
            print("  - API key expired")
            print("  - Insufficient permissions")
            print("  - Wrong API endpoint")
        elif response.status_code == 401:
            print("❌ 401 Unauthorized - Invalid authentication")
        elif response.status_code == 422:
            print("❌ 422 Unprocessable Entity - Invalid payload format")
        else:
            print(f"❌ Unexpected status: {response.status_code}")
        
        print(f"Response headers: {dict(response.headers)}")
        print(f"Response body: {response.text}")
        
    except Exception as e:
        print(f"❌ Request error: {e}")
        return False
    
    return False

if __name__ == "__main__":
    success = test_api_connection()
    
    if not success:
        print("\n💡 Troubleshooting Tips:")
        print("1. Check API key is valid and not expired")
        print("2. Verify you have correct permissions/scope")
        print("3. Check API documentation for correct endpoint URL")
        print("4. Contact API provider for support")
        print("5. The app will continue to work with mock responses")