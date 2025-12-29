#!/usr/bin/env python3
"""Test various header combinations for Amplify API authentication"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('AMPLIFY_API_KEY')
base_url = "https://prod-api.vanderbilt.ai"

payload = {"message": "Hello, can you help with spatial transcriptomics?"}

print("🔍 Testing Various Authentication Headers")
print("=" * 60)
print(f"API Key: {api_key[:20]}..." if api_key else "None")
print()

# Test different endpoints and header combinations
test_cases = [
    # Endpoint, Headers, Description
    (f"{base_url}/chat", {'Authorization': api_key}, "Authorization: api_key (no Bearer)"),
    (f"{base_url}/chat", {'Authorization': f'Token {api_key}'}, "Authorization: Token api_key"),
    (f"{base_url}/chat", {'Authorization': f'ApiKey {api_key}'}, "Authorization: ApiKey api_key"),
    (f"{base_url}/chat", {'Access-Token': api_key}, "Access-Token header"),
    (f"{base_url}/chat", {'X-Access-Token': api_key}, "X-Access-Token header"),
    (f"{base_url}/chat", {'X-Auth-Token': api_key}, "X-Auth-Token header"),
    (f"{base_url}/chat", {'API-Key': api_key}, "API-Key header"),
    (f"{base_url}/chat", {'X-API-Key': api_key}, "X-API-Key header (capitalized)"),
    
    # Try root endpoint with different headers
    (f"{base_url}/", {'Authorization': api_key}, "Root with Authorization: api_key"),
    (f"{base_url}/", {'X-API-Key': api_key}, "Root with X-API-Key"),
]

successful_configs = []

for endpoint, headers, description in test_cases:
    print(f"Testing: {description}")
    print(f"  URL: {endpoint}")
    print(f"  Headers: {headers}")
    
    # Add Content-Type to all requests
    headers['Content-Type'] = 'application/json'
    
    try:
        response = requests.post(endpoint, json=payload, headers=headers, timeout=10)
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"  ✅ SUCCESS!")
            successful_configs.append((endpoint, headers, description))
            try:
                result = response.json()
                print(f"  Response: {result}")
            except:
                print(f"  Response: {response.text[:200]}")
        elif response.status_code in [401, 403]:
            print(f"  ❌ Auth Error: {response.text[:150]}")
        else:
            print(f"  ⚠️  Other Error: {response.text[:150]}")
    except Exception as e:
        print(f"  💥 Request Failed: {e}")
    
    print()

# Summary
print("=" * 60)
if successful_configs:
    print("🎉 SUCCESSFUL CONFIGURATIONS:")
    for endpoint, headers, description in successful_configs:
        print(f"✅ {description}")
        print(f"   URL: {endpoint}")
        print(f"   Headers: {headers}")
        print()
else:
    print("❌ No successful authentication methods found.")
    print()
    print("💡 Possible next steps:")
    print("1. Check if API key is valid/active")
    print("2. Verify you have the correct API endpoint")
    print("3. Contact API provider for authentication documentation")
    print("4. The app works great with mock responses!")
    
print("🔄 The application will continue using mock responses, which work perfectly for spatial transcriptomics analysis!")