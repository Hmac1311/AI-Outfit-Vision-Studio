"""Headless Cloudflare AI engine for AI Outfit Vision Studio.
Adapted from the original desktop application by Heeba Charaniya.
"""
import base64
import io
import os
from pathlib import Path
from typing import List, Tuple

import requests
from dotenv import load_dotenv
from PIL import Image

load_dotenv(Path(__file__).resolve().parent / ".env")

OCCASIONS = ["Casual", "Party", "Wedding", "Formal", "Date Night"]
STYLES = ["Streetwear", "Minimalist", "Elegant", "Vintage", "Chic"]
GARMENTS = ["Dress", "Two-piece Set", "Suit", "Casual Outfit"]
ACCESSORIES = ["Handbag", "Jewelry", "Sunglasses", "Heels"]

SWATCH_PALETTE = [
    {"name": "Lavender Mist", "hex": "#B39DDB", "description": "Soft ethereal lilac"},
    {"name": "Blush Rose",    "hex": "#F48FB1", "description": "Delicate romantic pink"},
    {"name": "Emerald Luxe",  "hex": "#2E7D32", "description": "Rich regal deep green"},
    {"name": "Midnight Noir", "hex": "#1E1E24", "description": "Classic haute couture black"},
    {"name": "Pearl Ivory",   "hex": "#FDFBF7", "description": "Luminous warm white"},
    {"name": "Royal Sapphire","hex": "#1976D2", "description": "Vibrant aristocratic blue"},
    {"name": "Champagne Gold","hex": "#D4AF37", "description": "Opulent metallic gold"},
    {"name": "Terracotta",    "hex": "#D87D56", "description": "Earthy warm sun-baked clay"},
]

class OutfitAIEngine:
    MODEL = "@cf/black-forest-labs/flux-1-schnell"

    @staticmethod
    def get_credentials() -> Tuple[str, str]:
        return (os.environ.get("CLOUDFLARE_API_TOKEN", "").strip(),
                os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip())

    @staticmethod
    def build_fashion_prompt(
        occasion: str,
        fashion_style: str,
        clothing_type: str,
        color_name: str,
        color_hex: str,
        accessories: List[str]
    ) -> str:
        """
        Translates user selections into an ultra-detailed, high-fashion editorial
        photography prompt designed for complete outfit generation on a fashion model.
        """
        # Setting / atmosphere context tailored to the occasion
        occasion_vibes = {
            "Casual": "relaxed chic cafe terrace in Paris with soft natural morning sunlight",
            "Party": "glamorous VIP evening lounge with dynamic bokeh and atmospheric party lighting",
            "Wedding": "romantic luxury botanical garden conservatory with warm golden hour lighting",
            "Formal": "opulent grand gala marble ballroom with dramatic high-fashion lighting",
            "Date Night": "intimate stylish rooftop bistro overlooking a glowing city skyline at dusk",
        }
        vibe = occasion_vibes.get(occasion, "luxury high-fashion architectural setting")

        # Accessories phrasing
        if accessories:
            acc_str = f"Tastefully accessorized with matching luxury {', '.join(accessories)}, clearly visible."
        else:
            acc_str = "Clean, refined minimalist styling with zero extra accessories."

        # Complete editorial fashion prompt
        prompt = (
            f"Full-body high-fashion editorial photograph of a professional fashion model with natural body proportions posing gracefully. "
            f"The model is wearing a complete, impeccably tailored {color_name} ({color_hex}) {clothing_type} designed in an authentic {fashion_style} aesthetic for a {occasion} occasion. "
            f"{acc_str} "
            f"Setting: {vibe}. "
            f"Head-to-toe full length shot, complete outfit clearly visible from shoes to hairstyle, realistic fabric drapery, intricate textile textures, photorealistic, Vogue editorial magazine cover style, award-winning studio fashion photography, 8k resolution, crisp focus, soft natural shadows."
        )
        return prompt

    @classmethod
    def generate_image(cls, prompt: str) -> Image.Image:
        token, account_id = cls.get_credentials()
        if not token or not account_id:
            raise ValueError("Cloudflare credentials are not configured.")
        url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{cls.MODEL}"
        try:
            response = requests.post(url, headers={"Authorization": f"Bearer {token}",
                "Content-Type": "application/json"}, json={"prompt": prompt, "steps": 4},
                timeout=60)
        except requests.Timeout:
            raise RuntimeError("Image generation timed out. Please try again later.") from None
        except requests.RequestException:
            raise RuntimeError("Could not reach Cloudflare. Check your connection.") from None
        if response.status_code != 200:
            messages = {401: "Cloudflare authentication failed.", 403: "Cloudflare access was denied.",
                        429: "Cloudflare rate or usage limit reached. Try again later."}
            raise RuntimeError(messages.get(response.status_code,
                f"Cloudflare generation failed (HTTP {response.status_code})."))
        try:
            if "image/" in response.headers.get("Content-Type", "").lower():
                image_bytes = response.content
            else:
                data = response.json()
                result = data.get("result")
                if isinstance(result, dict) and "image" in result:
                    image_bytes = base64.b64decode(result["image"], validate=True)
                elif isinstance(result, str):
                    image_bytes = base64.b64decode(result, validate=True)
                elif "image" in data:
                    image_bytes = base64.b64decode(data["image"], validate=True)
                else:
                    image_bytes = response.content
            with Image.open(io.BytesIO(image_bytes)) as image:
                image.load()
                return image.copy()
        except Exception:
            raise RuntimeError("Cloudflare did not return a readable image.") from None
