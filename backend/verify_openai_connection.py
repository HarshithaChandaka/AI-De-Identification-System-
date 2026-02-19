import os
from dotenv import load_dotenv
from openai import OpenAI
import sys

# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
provider = os.getenv("LLM_PROVIDER")
model = os.getenv("LLM_MODEL")

print(f"--- Configuration Check ---")
print(f"Provider: {provider}")
print(f"Model: {model}")
print(f"API Key Present: {'Yes' if api_key else 'No'}")
if api_key:
    print(f"API Key (First 10 chars): {api_key[:10]}...")

if provider != "openai":
    print("❌ ERROR: Provider is not set to 'openai'. Fix your .env file.")
    sys.exit(1)

print(f"Base URL (env): {os.getenv('LLM_BASE_URL')}")

print("\n--- Testing OpenAI Connection ---")
try:
    # DEBUG: Explicitly check what base_url Client is using
    # FORCE base_url=None for OpenAI to avoid env leakage
    client = OpenAI(api_key=api_key, base_url=None)
    print(f"Client Base URL: {client.base_url}", flush=True)
    print("Sending request to OpenAI (timeout=5s)...", flush=True)
    
    response = client.chat.completions.create(
        model=model or "gpt-4o",
        messages=[
            {"role": "user", "content": "Say 'Connection Successful!'."}
        ],
        max_tokens=10,
        timeout=5.0
    )
    result = response.choices[0].message.content
    print(f"✅ Response Received: {result}", flush=True)

except Exception as e:
    print(f"❌ Connection Failed: {e}", flush=True)
