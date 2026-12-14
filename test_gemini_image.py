"""
Diagnostic Test Script for Google Gemini Image Generation
Course: Software Development for AI (Project 3)
"""

import os
import io
import sys
from dotenv import load_dotenv
from PIL import Image

# 1. Load Environment Variables from .env
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, ".env")
load_dotenv(env_path)

api_key = os.environ.get("GEMINI_API_KEY", "").strip()

print("=" * 60)
print("GEMINI API IMAGE GENERATION DIAGNOSTIC TEST")
print("=" * 60)

if not api_key:
    print("[ERROR] GEMINI_API_KEY was not found in environment or .env file.")
    sys.exit(1)

# Masked key for security
masked_key = api_key[:6] + "..." + api_key[-4:] if len(api_key) > 10 else "***"
print(f"[STATUS] API Key detected: {masked_key} (length: {len(api_key)})")

# 2. Import Google GenAI SDK
try:
    from google import genai
    from google.genai import types
    print("[STATUS] Successfully imported google-genai SDK.")
except ImportError as e:
    print(f"[ERROR] Failed to import google-genai: {e}")
    sys.exit(1)

# 3. Initialize Client
try:
    client = genai.Client(api_key=api_key)
    print("[STATUS] genai.Client initialized successfully.")
except Exception as e:
    print(f"[ERROR] Failed to initialize genai.Client: {e}")
    sys.exit(1)

# 4. Test Models starting with gemini-2.5-flash-image
models_to_test = [
    "gemini-2.5-flash-image",
    "gemini-3.1-flash-image",
    "gemini-3.1-flash-lite-image",
    "gemini-3-pro-image",
    "imagen-3.0-generate-002",
]

test_prompt = "Full-body high-fashion editorial photograph of a model in an elegant lavender evening dress, studio lighting."
print(f"[STATUS] Test Prompt: {test_prompt}")
print("-" * 60)

success = False

for model_name in models_to_test:
    print(f"\n--> Testing Model: {model_name}")
    try:
        # Check if model supports generate_content with response_modalities
        print(f"    Sending generate_content request with response_modalities=['IMAGE']...")
        response = client.models.generate_content(
            model=model_name,
            contents=test_prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
            )
        )
        print("    [RESPONSE RECEIVED]")
        
        # Check candidates for inline image data
        image_found = False
        if response and response.candidates:
            for c_idx, candidate in enumerate(response.candidates):
                if candidate.content and candidate.content.parts:
                    for p_idx, part in enumerate(candidate.content.parts):
                        if getattr(part, "inline_data", None) and part.inline_data.data:
                            img_data = part.inline_data.data
                            print(f"    [SUCCESS] Found inline image data ({len(img_data)} bytes) in candidate {c_idx}, part {p_idx}!")
                            img = Image.open(io.BytesIO(img_data))
                            output_filename = os.path.join(script_dir, f"test_generated_{model_name.replace('/', '_')}.png")
                            img.save(output_filename)
                            print(f"    [SAVED] Image successfully saved to: {output_filename}")
                            image_found = True
                            success = True
                            break
                        elif getattr(part, "text", None):
                            print(f"    [TEXT PART]: {part.text[:100]}...")
                if image_found:
                    break
        
        if not image_found:
            print("    [WARNING] Response was received, but no inline image data was found in parts.")
            
        if success:
            print(f"\n[VERIFIED] Model {model_name} successfully generated an image!")
            break

    except Exception as e:
        print(f"    [FAILED] Exception type: {type(e).__name__}")
        print(f"    [MESSAGE]: {e}")

print("\n" + "=" * 60)
if success:
    print("DIAGNOSTIC RESULT: SUCCESS - Image generated and saved!")
else:
    print("DIAGNOSTIC RESULT: FAILURE - None of the tested models produced an image.")
print("=" * 60)
