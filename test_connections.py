
import os
from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")

print("\n=== CompanyIQ API Connection Test ===\n")

# 1. Check environment variables
if not gemini_key or not tavily_key:
    raise ValueError("Missing API keys. Check your .env file.")

print("[OK] API keys loaded successfully.")

# 2. Test Tavily
print("\nTesting Tavily...")

try:
    tavily = TavilyClient(api_key=tavily_key)

    results = tavily.search(
        query="What does Tata Motors do?",
        max_results=3
    )

    print("[SUCCESS] Tavily connection working!")

    for result in results.get("results", []):
        print("\nTitle:", result.get("title"))
        print("URL:", result.get("url"))

except Exception as e:
    print("[FAILED] Tavily:", str(e))

# 3. Test Gemini model availability
print("\nTesting Gemini...")

try:
    client = genai.Client(api_key=gemini_key)

    models = client.models.list()

    print("[SUCCESS] Gemini connection working!")
    print("\nAvailable Gemini models:")

    for model in models:
        name = getattr(model, "name", "")
        if "gemini" in name.lower():
            print("-", name)

except Exception as e:
    print("[FAILED] Gemini:", str(e))

print("\n=== Connection Test Completed ===")
