#!/usr/bin/env python3
"""Test script to verify Groq API connection and format."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
api_url = "https://api.groq.com/openai/v1/chat/completions"

print(f"Testing Groq API connection...")
print(f"Model: {model}")
print(f"API URL: {api_url}")
print(f"API Key: {'*' * (len(api_key) - 4) + api_key[-4:] if api_key else 'NOT SET'}\n")

if not api_key:
    print("❌ ERROR: GROQ_API_KEY not set in .env file")
    exit(1)

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# Test 1: Simple request with system message
print("Test 1: Simple request with system message...")
payload1 = {
    "model": model,
    "messages": [
        {
            "role": "system",
            "content": "You are a helpful assistant."
        },
        {
            "role": "user",
            "content": "Say hello in one word"
        }
    ],
    "max_tokens": 10
}

try:
    response = requests.post(api_url, headers=headers, json=payload1, timeout=30)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Success! Response: {result['choices'][0]['message']['content']}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n" + "="*50 + "\n")

# Test 2: Check available models
print("Test 2: Checking available models...")
models_url = "https://api.groq.com/openai/v1/models"
try:
    response = requests.get(models_url, headers=headers, timeout=30)
    if response.status_code == 200:
        models = response.json()
        print("✅ Available models:")
        for model_data in models.get("data", []):
            model_id = model_data.get("id", "unknown")
            print(f"  - {model_id}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")

