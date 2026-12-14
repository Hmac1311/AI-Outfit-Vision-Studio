"""
========================================================================================
Cloudflare Workers AI - Image Generation Diagnostic Test
Course: Software Development for AI (Project 3)
Created by Heeba Charaniya
========================================================================================
Tests whether the configured Cloudflare API token and Account ID can generate
and save an actual AI fashion image using @cf/black-forest-labs/flux-1-schnell.
========================================================================================
"""

import os
import sys
import io
import json
import base64
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image
import requests

# 1. Load environment variables from .env
SCRIPT_DIR = Path(__file__).resolve().parent
ENV_PATH = SCRIPT_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

print("=" * 60)
print("CLOUDFLARE WORKERS AI - FLUX.1 SCHNELL DIAGNOSTIC TEST")
print("=" * 60)

# 2. Confirm both credentials exist without printing their actual values
api_token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()

if not api_token or not account_id:
    print("[ERROR] Missing Cloudflare credentials in .env file.")
    if not api_token:
        print("  - CLOUDFLARE_API_TOKEN: NOT FOUND")
    else:
        print(f"  - CLOUDFLARE_API_TOKEN: Found (length: {len(api_token)})")
    if not account_id:
        print("  - CLOUDFLARE_ACCOUNT_ID: NOT FOUND")
    else:
        print(f"  - CLOUDFLARE_ACCOUNT_ID: Found (length: {len(account_id)})")
    sys.exit(1)

# Masked confirmation
masked_token = f"{api_token[:4]}...{api_token[-4:]}" if len(api_token) > 8 else "***"
masked_account = f"{account_id[:4]}...{account_id[-4:]}" if len(account_id) > 8 else "***"
print(f"[STATUS] Cloudflare API Token detected: {masked_token} (length: {len(api_token)})")
print(f"[STATUS] Cloudflare Account ID detected: {masked_account} (length: {len(account_id)})")

# 3. Model & Endpoint Configuration
MODEL = "@cf/black-forest-labs/flux-1-schnell"
API_URL = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{MODEL}"

headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json",
}

# Fashion test prompt
test_prompt = (
    "Full-body high-fashion editorial photograph of a professional model in an elegant "
    "lavender evening dress, studio lighting, runway photography."
)

payload = {
    "prompt": test_prompt,
    "steps": 4,  # Low inference steps supported by FLUX.1 Schnell to conserve free-tier usage
}

print(f"\n[STATUS] Target Model: {MODEL}")
print(f"[STATUS] Endpoint: https://api.cloudflare.com/client/v4/accounts/{masked_account}/ai/run/{MODEL}")
print(f"[STATUS] Sending image-generation request (steps=4)...")

output_file = SCRIPT_DIR / "cloudflare_test.png"

try:
    response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
    print(f"[STATUS] HTTP Response Status Code: {response.status_code}")
    
    if response.status_code != 200:
        print(f"[ERROR] Request failed with HTTP {response.status_code}")
        print(f"[RESPONSE]: {response.text[:500]}")
        sys.exit(1)

    content_type = response.headers.get("Content-Type", "")
    print(f"[STATUS] Content-Type: {content_type}")

    image_bytes = None

    # Handle binary image response
    if "image/" in content_type:
        image_bytes = response.content
    else:
        # Handle JSON Base64 response
        data = response.json()
        if "result" in data and isinstance(data["result"], dict) and "image" in data["result"]:
            b64_data = data["result"]["image"]
            image_bytes = base64.b64decode(b64_data)
        elif "result" in data and isinstance(data["result"], str):
            image_bytes = base64.b64decode(data["result"])
        elif "image" in data:
            image_bytes = base64.b64decode(data["image"])
        else:
            # Check raw content
            image_bytes = response.content

    # Validate image bytes with Pillow
    img = Image.open(io.BytesIO(image_bytes))
    print(f"[STATUS] Image decoded successfully! Format: {img.format}, Size: {img.size}, Mode: {img.mode}")

    # Save test image
    img.save(output_file, format="PNG")
    print(f"[SUCCESS] Image saved to: {output_file}")
    
    # Verify file was written and is non-empty
    if output_file.exists() and output_file.stat().st_size > 0:
        print(f"[VERIFIED] Valid image file generated ({output_file.stat().st_size} bytes)!")
        print("=" * 60)
        print("DIAGNOSTIC RESULT: SUCCESS - Cloudflare Workers AI FLUX.1 Schnell is working!")
        print("=" * 60)
    else:
        print("[ERROR] Output file was not created or is empty.")
        sys.exit(1)

except Exception as e:
    print(f"\n[ERROR] Exception occurred during Cloudflare Workers AI call: {e}")
    print("=" * 60)
    print("DIAGNOSTIC RESULT: FAILURE")
    print("=" * 60)
    sys.exit(1)
