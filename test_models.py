
import os
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# Test the models already identified in your AI Studio list.
CANDIDATE_MODELS = [
    "gemini-4-hydrogen",
    "gemini-4-argon",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
]

print("\n========== COMPANYIQ MODEL TEST ==========\n")

working_model = None

for model in CANDIDATE_MODELS:

    print(f"Testing {model}...")

    try:
        response = client.models.generate_content(
            model=model,
            contents="Reply with exactly: COMPANYIQ READY",
            config={
                "max_output_tokens": 30
            }
        )

        if response.text:
            print("[SUCCESS] Model is responding.")
            print("Response:", response.text.strip())

            working_model = model
            break

        else:
            print("[WARNING] Empty response.")

    except APIError as error:
        print(f"[FAILED] API Error: {error.code}")
        print(error.message)

    except Exception as error:
        print(f"[FAILED] {type(error).__name__}: {error}")

print("\n========== RESULT ==========")

if working_model:
    print("Working model:", working_model)
    print("\nUpdate your .env to:")
    print(f"GEMINI_MODEL={working_model}")
else:
    print("No candidate model responded successfully.")
    print("Check API availability, quota and project settings.")
