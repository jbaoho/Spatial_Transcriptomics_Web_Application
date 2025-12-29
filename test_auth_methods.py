#!/usr/bin/env python3
"""Test different authentication methods for Amplify API"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_url = os.getenv('AMPLIFY_API_URL', 'https://prod-api.vanderbilt.ai/')
api_key = os.getenv('AMPLIFY_API_KEY')

payload = {"message": "Hello, can you help with spatial transcriptomics?"}

print("🔧 Testing Different Authentication Methods")
print("=" * 50)
print(f"API URL: {api_url}")
print(f"API Key: {api_key[:20]}..." if api_key else "None")
print()

# Method 1: Bearer token
print("Method 1: Authorization: Bearer token")
try:
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    response = requests.post(api_url, json=payload, headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ SUCCESS with Bearer token!")
    else:
        print(f"Response: {response.text[:200]}")
except Exception as e:
    print(f"Error: {e}")

print()

# Method 2: x-api-key header
print("Method 2: x-api-key header")
try:
    headers = {
        'x-api-key': api_key,
        'Content-Type': 'application/json'
    }
    response = requests.post(api_url, json=payload, headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ SUCCESS with x-api-key!")
        print(f"Response: {response.json()}")
    else:
        print(f"Response: {response.text[:200]}")
except Exception as e:
    print(f"Error: {e}")

print()

# Method 3: Try different endpoints with x-api-key
endpoints = [
    "https://prod-api.vanderbilt.ai/chat",
    "https://prod-api.vanderbilt.ai/v1/chat", 
    "https://prod-api.vanderbilt.ai/api/chat",
    "https://prod-api.vanderbilt.ai/generate",
    "https://prod-api.vanderbilt.ai/v1/generate"
]

print("Method 3: Testing endpoints with x-api-key...")
headers = {
    'x-api-key': api_key,
    'Content-Type': 'application/json'
}

for endpoint in endpoints:
    try:
        response = requests.post(endpoint, json=payload, headers=headers, timeout=10)
        print(f"{endpoint}: {response.status_code}")
        if response.status_code == 200:
            print(f"✅ SUCCESS! Use endpoint: {endpoint}")
            break
        elif response.status_code != 404:
            print(f"  Response: {response.text[:100]}")
    except Exception as e:
        print(f"{endpoint}: Error - {e}")

print("\n💡 Try updating your backend and test again!")