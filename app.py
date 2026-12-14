"""
========================================================================================
AI Outfit Vision Studio
Created by Heeba Charaniya
Course: Software Development for AI (Project 3)
========================================================================================
Description:
    A modern, fashion-inspired Python desktop application built with Tkinter and
    Cloudflare Workers AI REST API using Black Forest Labs FLUX.1 Schnell
    (@cf/black-forest-labs/flux-1-schnell).

    The application allows users to customize a complete fashion outfit through
    interactive non-text controls (occasion, fashion style, clothing type, clickable
    color swatches, and accessory toggles), translates the selections into a detailed
    fashion editorial prompt, contacts Cloudflare Workers AI in a background thread,
    and displays the generated full-body fashion model image directly inside the
    Runway Showcase viewport of the main application window without opening any
    separate popup windows.

Dependencies:
    - requests (Cloudflare Workers AI REST API communication)
    - pillow (PIL image decoding, scaling & Tkinter display)
    - python-dotenv (Secure .env file loading for Cloudflare credentials)
========================================================================================
"""

import os
import io
import sys
import json
import base64
import threading
import tkinter as tk
from tkinter import ttk, filedialog
from typing import List, Optional, Tuple

# Try loading python-dotenv to securely load credentials from .env
try:
    from dotenv import load_dotenv
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    load_dotenv(os.path.join(_script_dir, ".env"))
    load_dotenv()
except ImportError:
    pass

# Import Pillow for image manipulation and Tkinter integration
try:
    from PIL import Image, ImageTk, ImageDraw, ImageFont
except ImportError:
    print("Error: Pillow is required. Install it using: pip install pillow")
    sys.exit(1)

# Import requests for Cloudflare Workers AI REST API
try:
    import requests
except ImportError:
    print("Error: requests is required. Install it using: pip install requests")
    sys.exit(1)


# ======================================================================================
# 1. DESIGN THEME & COLOR PALETTE (Lavender, Cream & White)
# ======================================================================================
# Fashion-inspired luxury color palette matching assignment specifications
THEME = {
    # Backgrounds
    "bg_main": "#FAF8F5",          # Warm delicate cream background
    "bg_card": "#FFFFFF",          # Crisp white for content cards
    "bg_header": "#F3EEF9",        # Soft lavender cream for top banner
    "bg_subcard": "#F8F6FB",       # Very light lilac tint for visual summary
    
    # Lavender & Accent tones
    "primary": "#7E57C2",          # Elegant lavender / deep lilac
    "primary_hover": "#6A41B0",    # Darker lilac for button hover states
    "primary_light": "#EDE7F6",    # Soft lilac for active badges and highlights
    "primary_dark": "#4A2885",     # Deep royal purple for emphasis
    
    # Borders & Dividers
    "border": "#E5DEF0",           # Subtle soft lavender card borders
    "border_active": "#7E57C2",    # Highlight border for selected items
    
    # Typography colors
    "text_dark": "#2B2236",        # Deep plum charcoal for primary text
    "text_muted": "#756A82",       # Soft heather grey for secondary labels
    "text_light": "#FFFFFF",       # Pure white text for buttons & dark badges
    
    # Status badges
    "status_ok": "#2E7D32",        # Calming green for success
    "status_working": "#E65100",   # Warm amber for in-progress
    "status_err": "#C62828",       # Crimson for errors
}

# Curated Fashion Color Palette for Interactive Swatches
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


# ======================================================================================
# 2. CLOUDFLARE WORKERS AI IMAGE GENERATION ENGINE
# ======================================================================================
class OutfitAIEngine:
    """
    Handles translation of fashion choices into detailed AI prompts and coordinates
    image generation with Cloudflare Workers AI REST API using FLUX.1 Schnell.
    """

    MODEL = "@cf/black-forest-labs/flux-1-schnell"

    @staticmethod
    def get_credentials() -> Tuple[str, str]:
        """
        Securely retrieves Cloudflare API token and Account ID from environment or .env.
        Never hard-codes or prints sensitive credentials.
        """
        token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
        account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
        return token, account_id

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
        """
        Calls the Cloudflare Workers AI REST API using FLUX.1 Schnell.
        Decodes the returned image (Base64 JSON or binary stream) and returns a Pillow Image.
        Prints detailed diagnostic logs to the terminal for debugging.
        """
        token, account_id = cls.get_credentials()

        # Diagnostic: Confirm credentials exist without exposing actual secrets
        if not token or not account_id:
            missing = []
            if not token:
                missing.append("CLOUDFLARE_API_TOKEN")
            if not account_id:
                missing.append("CLOUDFLARE_ACCOUNT_ID")
            print(f"[STUDIO DEBUG] Credentials missing: {', '.join(missing)}")
            raise ValueError(
                f"Missing Cloudflare credentials in .env: {', '.join(missing)}.\n"
                "Please configure CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in your .env file."
            )

        masked_token = f"{token[:4]}...{token[-4:]}" if len(token) > 8 else "***"
        masked_acc = f"{account_id[:4]}...{account_id[-4:]}" if len(account_id) > 8 else "***"
        print(f"[STUDIO DEBUG] Cloudflare API Token detected: YES ({masked_token}, length: {len(token)})")
        print(f"[STUDIO DEBUG] Cloudflare Account ID detected: YES ({masked_acc}, length: {len(account_id)})")
        print(f"[STUDIO DEBUG] Selected Model: {cls.MODEL}")

        api_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{cls.MODEL}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        
        # FLUX.1 Schnell parameter configuration: 4 inference steps for optimal speed and quota conservation
        payload = {
            "prompt": prompt,
            "steps": 4,
        }

        print(f"[STUDIO DEBUG] Sending REST POST request to Cloudflare Workers AI endpoint...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)
        print(f"[STUDIO DEBUG] HTTP Response Status Code: {response.status_code}")

        # Check for HTTP errors
        if response.status_code != 200:
            err_msg = response.text
            try:
                err_data = response.json()
                if "errors" in err_data and err_data["errors"]:
                    err_msg = err_data["errors"][0].get("message", response.text)
            except Exception:
                pass
            print(f"[STUDIO DEBUG] Cloudflare Workers AI API returned error: {err_msg}")
            raise RuntimeError(f"Cloudflare API Error (HTTP {response.status_code}): {err_msg}")

        # Decode image data
        content_type = response.headers.get("Content-Type", "")
        print(f"[STUDIO DEBUG] Response Content-Type: {content_type}")

        image_bytes = None
        if "image/" in content_type:
            # Direct binary image response
            image_bytes = response.content
        else:
            # JSON response containing Base64 image data
            data = response.json()
            if "result" in data and isinstance(data["result"], dict) and "image" in data["result"]:
                image_bytes = base64.b64decode(data["result"]["image"])
            elif "result" in data and isinstance(data["result"], str):
                image_bytes = base64.b64decode(data["result"])
            elif "image" in data:
                image_bytes = base64.b64decode(data["image"])
            else:
                image_bytes = response.content

        if not image_bytes:
            print("[STUDIO DEBUG] Response contains image data: NO")
            raise RuntimeError("Cloudflare Workers AI responded, but no image data was found in the payload.")

        # Convert to Pillow Image
        image = Image.open(io.BytesIO(image_bytes))
        print(f"[STUDIO DEBUG] Response contains image data: YES (format: {image.format}, size: {image.size})")
        return image


# ======================================================================================
# 3. GRAPHICAL USER INTERFACE (Tkinter GUI)
# ======================================================================================
class AIOutfitVisionStudioApp:
    """
    Main Tkinter Desktop Application for AI Outfit Vision Studio.
    Provides a lavender, cream, and white fashion studio interface.
    All outfit generation and image display occurs inside the primary window.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AI Outfit Vision Studio — Created by Heeba Charaniya")
        self.root.geometry("1200x750")
        self.root.minsize(1020, 680)
        self.root.configure(bg=THEME["bg_main"])

        # State Variables
        self.selected_color = tk.StringVar(value=SWATCH_PALETTE[0]["name"])
        self.selected_color_hex = tk.StringVar(value=SWATCH_PALETTE[0]["hex"])
        self.selected_occasion = tk.StringVar(value="Date Night")
        self.selected_style = tk.StringVar(value="Elegant")
        self.selected_clothing = tk.StringVar(value="Dress")
        
        # Accessory Checkbox Variables (Boolean)
        self.acc_handbag = tk.BooleanVar(value=True)
        self.acc_jewelry = tk.BooleanVar(value=True)
        self.acc_sunglasses = tk.BooleanVar(value=False)
        self.acc_heels = tk.BooleanVar(value=True)

        # Output / Results State
        self.current_pil_image: Optional[Image.Image] = None
        self.current_photo_image: Optional[ImageTk.PhotoImage] = None
        self.last_generated_prompt: str = ""
        self.is_generating: bool = False

        # Build UI Structure
        self._configure_styles()
        self._build_header()
        self._build_main_content()
        self._build_status_bar()

        # Initialize Default State
        self._update_color_selection(SWATCH_PALETTE[0]["name"], SWATCH_PALETTE[0]["hex"])
        self._render_placeholder_image()
        self._update_visual_summary()

    # ----------------------------------------------------------------------------------
    # UI Styling & Configuration
    # ----------------------------------------------------------------------------------
    def _configure_styles(self):
        """Configures ttk styles for a modern, sleek fashion-oriented aesthetic."""
        style = ttk.Style()
        style.theme_use("clam")

        # Dropdowns (Combobox) styling
        style.configure(
            "Fashion.TCombobox",
            fieldbackground="#FFFFFF",
            background=THEME["bg_card"],
            foreground=THEME["text_dark"],
            arrowcolor=THEME["primary"],
            bordercolor=THEME["border"],
            lightcolor=THEME["border"],
            darkcolor=THEME["border"],
            font=("Segoe UI", 10),
            padding=6,
        )
        style.map(
            "Fashion.TCombobox",
            fieldbackground=[("readonly", "#FFFFFF")],
            selectbackground=[("readonly", THEME["primary_light"])],
            selectforeground=[("readonly", THEME["primary_dark"])],
        )

        # Progressbar styling
        style.configure(
            "Fashion.Horizontal.TProgressbar",
            troughcolor=THEME["bg_subcard"],
            background=THEME["primary"],
            bordercolor=THEME["border"],
            lightcolor=THEME["primary"],
            darkcolor=THEME["primary"],
        )

    # ----------------------------------------------------------------------------------
    # Top Header Banner
    # ----------------------------------------------------------------------------------
    def _build_header(self):
        """
        Requirement 1 & 2: Prominently display studio branding and creator credit
        alongside Cloudflare Workers AI status indicator.
        """
        header_frame = tk.Frame(self.root, bg=THEME["bg_header"], padx=25, pady=16)
        header_frame.pack(fill=tk.X, side=tk.TOP)

        # Left side: Studio Title & Creator Attribution
        title_box = tk.Frame(header_frame, bg=THEME["bg_header"])
        title_box.pack(side=tk.LEFT, fill=tk.Y)

        title_label = tk.Label(
            title_box,
            text="AI Outfit Vision Studio",
            font=("Segoe UI", 20, "bold"),
            bg=THEME["bg_header"],
            fg=THEME["primary_dark"],
        )
        title_label.pack(anchor="w")

        subtitle_label = tk.Label(
            title_box,
            text="AI Outfit Vision Studio — Created by Heeba Charaniya  ✦  Software Development for AI Project 3",
            font=("Segoe UI", 10, "italic"),
            bg=THEME["bg_header"],
            fg=THEME["text_muted"],
        )
        subtitle_label.pack(anchor="w", pady=(2, 0))

        # Right side: Cloudflare Workers AI Status Badge (no popup or manual entry needed)
        api_box = tk.Frame(header_frame, bg=THEME["bg_header"])
        api_box.pack(side=tk.RIGHT, fill=tk.Y)

        token, account_id = OutfitAIEngine.get_credentials()
        has_creds = bool(token and account_id)
        status_text = "Model: FLUX.1 Schnell | Cloudflare AI: Ready" if has_creds else "Model: FLUX.1 Schnell | Cloudflare AI: Credentials Missing"
        status_fg = THEME["status_ok"] if has_creds else THEME["status_working"]

        self.api_status_badge = tk.Label(
            api_box,
            text=status_text,
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_subcard"],
            fg=status_fg,
            padx=12,
            pady=5,
            relief=tk.FLAT,
            bd=1,
            highlightbackground=THEME["border"],
            highlightthickness=1,
        )
        self.api_status_badge.pack(side=tk.RIGHT)

        # Thin lavender separator line beneath header
        sep = tk.Frame(self.root, bg=THEME["border"], height=1)
        sep.pack(fill=tk.X, side=tk.TOP)

    # ----------------------------------------------------------------------------------
    # Main Content Area (Two Columns: Controls on Left, Showcase on Right)
    # ----------------------------------------------------------------------------------
    def _build_main_content(self):
        """Constructs the two-column layout with customizable controls & image display."""
        content_panes = tk.Frame(self.root, bg=THEME["bg_main"], padx=18, pady=14)
        content_panes.pack(fill=tk.BOTH, expand=True)

        # Left Column: Customization Controls
        left_card = tk.Frame(
            content_panes,
            bg=THEME["bg_card"],
            bd=1,
            relief=tk.FLAT,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=18,
            pady=16,
            width=430,
        )
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_card.pack_propagate(False)

        self._build_customization_controls(left_card)

        # Right Column: Generated Image Showcase & Visual Summary
        right_card = tk.Frame(
            content_panes,
            bg=THEME["bg_card"],
            bd=1,
            relief=tk.FLAT,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=18,
            pady=16,
        )
        right_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_showcase_area(right_card)

    # ----------------------------------------------------------------------------------
    # Customization Controls (Interactive non-text inputs)
    # ----------------------------------------------------------------------------------
    def _build_customization_controls(self, parent: tk.Frame):
        """Builds all interactive customization inputs requested in project requirements."""
        
        # Section Header
        sec_title = tk.Label(
            parent,
            text="✨ Outfit Customization Studio",
            font=("Segoe UI", 13, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["primary_dark"],
        )
        sec_title.pack(anchor="w", pady=(0, 10))

        # 1. Occasion Dropdown
        self._create_input_label(parent, "1. Select Occasion")
        occasions = ["Casual", "Party", "Wedding", "Formal", "Date Night"]
        self.combo_occasion = ttk.Combobox(
            parent,
            textvariable=self.selected_occasion,
            values=occasions,
            state="readonly",
            style="Fashion.TCombobox",
        )
        self.combo_occasion.pack(fill=tk.X, pady=(0, 8))
        self.combo_occasion.bind("<<ComboboxSelected>>", lambda e: self._update_visual_summary())

        # 2. Fashion Style Dropdown
        self._create_input_label(parent, "2. Fashion Style Aesthetic")
        styles = ["Streetwear", "Minimalist", "Elegant", "Vintage", "Chic"]
        self.combo_style = ttk.Combobox(
            parent,
            textvariable=self.selected_style,
            values=styles,
            state="readonly",
            style="Fashion.TCombobox",
        )
        self.combo_style.pack(fill=tk.X, pady=(0, 8))
        self.combo_style.bind("<<ComboboxSelected>>", lambda e: self._update_visual_summary())

        # 3. Clothing Type Dropdown
        self._create_input_label(parent, "3. Garment Type")
        clothing_types = ["Dress", "Two-piece Set", "Suit", "Casual Outfit"]
        self.combo_clothing = ttk.Combobox(
            parent,
            textvariable=self.selected_clothing,
            values=clothing_types,
            state="readonly",
            style="Fashion.TCombobox",
        )
        self.combo_clothing.pack(fill=tk.X, pady=(0, 10))
        self.combo_clothing.bind("<<ComboboxSelected>>", lambda e: self._update_visual_summary())

        # 4. Interactive Clickable Color Palette Swatches
        color_header_frame = tk.Frame(parent, bg=THEME["bg_card"])
        color_header_frame.pack(fill=tk.X, pady=(0, 4))

        color_lbl = tk.Label(
            color_header_frame,
            text="4. Palette Swatch:",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_dark"],
        )
        color_lbl.pack(side=tk.LEFT)

        self.color_name_badge = tk.Label(
            color_header_frame,
            text=self.selected_color.get(),
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary_light"],
            fg=THEME["primary_dark"],
            padx=8,
            pady=1,
            relief=tk.FLAT,
        )
        self.color_name_badge.pack(side=tk.LEFT, padx=(6, 0))

        # Swatch buttons frame (2 rows of 4 circular swatches)
        swatch_frame = tk.Frame(parent, bg=THEME["bg_card"])
        swatch_frame.pack(fill=tk.X, pady=(2, 10))

        self.swatch_canvases = {}
        for idx, swatch in enumerate(SWATCH_PALETTE):
            row = idx // 4
            col = idx % 4
            
            c = tk.Canvas(
                swatch_frame,
                width=38,
                height=38,
                bg=THEME["bg_card"],
                highlightthickness=0,
                cursor="hand2",
            )
            c.grid(row=row, column=col, padx=5, pady=4)
            c.bind("<Button-1>", lambda event, s=swatch: self._on_swatch_clicked(s["name"], s["hex"]))
            self.swatch_canvases[swatch["name"]] = (c, swatch)

        # 5. Accessory Checkboxes
        self._create_input_label(parent, "5. Luxury Accessories")
        acc_frame = tk.Frame(parent, bg=THEME["bg_subcard"], bd=1, relief=tk.FLAT, padx=8, pady=6)
        acc_frame.pack(fill=tk.X, pady=(0, 12))

        accessories_config = [
            ("Handbag", self.acc_handbag, 0, 0),
            ("Jewelry", self.acc_jewelry, 0, 1),
            ("Sunglasses", self.acc_sunglasses, 1, 0),
            ("Heels", self.acc_heels, 1, 1),
        ]
        for name, var, r, c in accessories_config:
            cb = tk.Checkbutton(
                acc_frame,
                text=name,
                variable=var,
                font=("Segoe UI", 9, "bold"),
                bg=THEME["bg_subcard"],
                fg=THEME["text_dark"],
                activebackground=THEME["bg_subcard"],
                activeforeground=THEME["primary_dark"],
                selectcolor="#FFFFFF",
                cursor="hand2",
                command=self._update_visual_summary,
            )
            cb.grid(row=r, column=c, sticky="w", padx=6, pady=4)

        # "Generate My Outfit" Button
        self.generate_btn = tk.Button(
            parent,
            text="✨ Generate My Outfit ✨",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["primary"],
            fg=THEME["text_light"],
            activebackground=THEME["primary_hover"],
            activeforeground=THEME["text_light"],
            relief=tk.FLAT,
            bd=0,
            padx=14,
            pady=12,
            cursor="hand2",
            command=self._start_outfit_generation,
        )
        self.generate_btn.pack(fill=tk.X, pady=(6, 8))

        # Live Progressbar
        self.progress_bar = ttk.Progressbar(
            parent,
            mode="indeterminate",
            style="Fashion.Horizontal.TProgressbar",
            length=100,
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 4))
        self.progress_bar.stop()

    def _create_input_label(self, parent: tk.Frame, text: str):
        """Helper to create consistent input headers."""
        label = tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_dark"],
        )
        label.pack(anchor="w", pady=(2, 2))
        return label

    # ----------------------------------------------------------------------------------
    # Color Swatch Rendering & Interactivity
    # ----------------------------------------------------------------------------------
    def _draw_all_swatches(self):
        """Draws circular fashion swatches with active selection rings."""
        current_sel = self.selected_color.get()

        for name, (canvas, swatch) in self.swatch_canvases.items():
            canvas.delete("all")
            hex_color = swatch["hex"]
            is_selected = (name == current_sel)

            if is_selected:
                # Outer purple active halo ring
                canvas.create_oval(2, 2, 36, 36, outline=THEME["primary"], width=2)
                # Inner white contrast margin
                canvas.create_oval(4, 4, 34, 34, fill="#FFFFFF", outline="#FFFFFF")
                # Main color circle
                canvas.create_oval(6, 6, 32, 32, fill=hex_color, outline=THEME["border"])
                # Inner checkmark for selected color
                indicator_color = "#FFFFFF" if name not in ("Pearl Ivory", "Lavender Mist") else THEME["primary_dark"]
                canvas.create_text(19, 19, text="✓", fill=indicator_color, font=("Segoe UI", 9, "bold"))
            else:
                # Subtle border for unselected
                canvas.create_oval(5, 5, 33, 33, fill=hex_color, outline=THEME["border"], width=1)

    def _on_swatch_clicked(self, name: str, hex_color: str):
        """Handles user clicking a color swatch."""
        self._update_color_selection(name, hex_color)

    def _update_color_selection(self, name: str, hex_color: str):
        """Updates color state, active swatch visuals, and summary card."""
        self.selected_color.set(name)
        self.selected_color_hex.set(hex_color)
        self.color_name_badge.config(text=f"{name}")
        self._draw_all_swatches()
        self._update_visual_summary()

    # ----------------------------------------------------------------------------------
    # Right Showcase Area (Generated Image & Visual Summary)
    # ----------------------------------------------------------------------------------
    def _build_showcase_area(self, parent: tk.Frame):
        """
        Displays the generated image directly inside the same window alongside
        a visual summary of the user's selected customization options.
        """
        # Showcase Header
        top_bar = tk.Frame(parent, bg=THEME["bg_card"])
        top_bar.pack(fill=tk.X, pady=(0, 10))

        showcase_title = tk.Label(
            top_bar,
            text="👗 Runway Showcase & Visual Summary",
            font=("Segoe UI", 13, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["primary_dark"],
        )
        showcase_title.pack(side=tk.LEFT)

        # "Save Outfit" Button (Enabled once an image is generated)
        self.save_btn = tk.Button(
            top_bar,
            text="💾 Save Outfit",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_subcard"],
            fg=THEME["primary_dark"],
            activebackground=THEME["primary_light"],
            activeforeground=THEME["primary_dark"],
            relief=tk.FLAT,
            bd=1,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=12,
            pady=4,
            cursor="hand2",
            state=tk.DISABLED,
            command=self._save_image_to_file,
        )
        self.save_btn.pack(side=tk.RIGHT)

        # Main Split Frame: Left is Image Canvas, Right is Visual Summary
        gallery_frame = tk.Frame(parent, bg=THEME["bg_card"])
        gallery_frame.pack(fill=tk.BOTH, expand=True)

        # Left sub-pane: Image Viewport
        img_container = tk.Frame(
            gallery_frame,
            bg=THEME["bg_subcard"],
            bd=1,
            relief=tk.FLAT,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=8,
            pady=8,
        )
        img_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))

        self.image_label = tk.Label(
            img_container,
            bg=THEME["bg_subcard"],
            bd=0,
        )
        self.image_label.pack(fill=tk.BOTH, expand=True)

        # Right sub-pane: Visual Summary Card & Prompt Inspector
        summary_panel = tk.Frame(gallery_frame, bg=THEME["bg_card"], width=320)
        summary_panel.pack(side=tk.LEFT, fill=tk.BOTH)
        summary_panel.pack_propagate(False)

        self._build_visual_summary_card(summary_panel)

    def _build_visual_summary_card(self, parent: tk.Frame):
        """Constructs the visual summary chips and prompt inspector box."""
        card = tk.Frame(
            parent,
            bg=THEME["bg_subcard"],
            bd=1,
            relief=tk.FLAT,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        card.pack(fill=tk.BOTH, expand=True)

        title = tk.Label(
            card,
            text="Curated Look Details",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["bg_subcard"],
            fg=THEME["primary_dark"],
        )
        title.pack(anchor="w", pady=(0, 10))

        # Dynamic Badges
        self.badge_occasion = self._create_summary_item(card, "Occasion:", "Date Night")
        self.badge_style = self._create_summary_item(card, "Style:", "Elegant")
        self.badge_clothing = self._create_summary_item(card, "Garment:", "Dress")
        self.badge_color = self._create_summary_item(card, "Palette:", "Lavender Mist")
        self.badge_accessories = self._create_summary_item(card, "Accessories:", "Handbag, Jewelry, Heels")

        # Divider
        div = tk.Frame(card, bg=THEME["border"], height=1)
        div.pack(fill=tk.X, pady=(12, 10))

        # Prompt Inspector Header
        prompt_header = tk.Frame(card, bg=THEME["bg_subcard"])
        prompt_header.pack(fill=tk.X, pady=(0, 4))

        prompt_lbl = tk.Label(
            prompt_header,
            text="AI Fashion Prompt:",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_subcard"],
            fg=THEME["text_dark"],
        )
        prompt_lbl.pack(side=tk.LEFT)

        copy_btn = tk.Button(
            prompt_header,
            text="📋 Copy",
            font=("Segoe UI", 8),
            bg="#FFFFFF",
            fg=THEME["primary_dark"],
            relief=tk.FLAT,
            bd=1,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=6,
            pady=1,
            cursor="hand2",
            command=self._copy_prompt_to_clipboard,
        )
        copy_btn.pack(side=tk.RIGHT)

        # Read-only text box for the prompt
        self.prompt_textbox = tk.Text(
            card,
            font=("Segoe UI", 8),
            bg="#FFFFFF",
            fg=THEME["text_dark"],
            bd=1,
            relief=tk.FLAT,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            wrap=tk.WORD,
            height=9,
            padx=8,
            pady=8,
        )
        self.prompt_textbox.pack(fill=tk.BOTH, expand=True)

    def _create_summary_item(self, parent: tk.Frame, label_text: str, default_val: str) -> tk.Label:
        """Helper to create clean visual summary rows."""
        row = tk.Frame(parent, bg=THEME["bg_subcard"])
        row.pack(fill=tk.X, pady=3)

        lbl = tk.Label(
            row,
            text=label_text,
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_subcard"],
            fg=THEME["text_muted"],
            width=11,
            anchor="w",
        )
        lbl.pack(side=tk.LEFT)

        val_lbl = tk.Label(
            row,
            text=default_val,
            font=("Segoe UI", 9),
            bg=THEME["bg_subcard"],
            fg=THEME["text_dark"],
            anchor="w",
            wraplength=190,
            justify=tk.LEFT,
        )
        val_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        return val_lbl

    def _update_visual_summary(self):
        """Updates the visual summary values and regenerates the current prompt preview."""
        # Gather current accessories list
        acc_list = []
        if self.acc_handbag.get():
            acc_list.append("Handbag")
        if self.acc_jewelry.get():
            acc_list.append("Jewelry")
        if self.acc_sunglasses.get():
            acc_list.append("Sunglasses")
        if self.acc_heels.get():
            acc_list.append("Heels")

        # Update Badges
        self.badge_occasion.config(text=self.selected_occasion.get())
        self.badge_style.config(text=self.selected_style.get())
        self.badge_clothing.config(text=self.selected_clothing.get())
        self.badge_color.config(text=f"{self.selected_color.get()} ({self.selected_color_hex.get()})")
        self.badge_accessories.config(text=", ".join(acc_list) if acc_list else "None")

        # Rebuild and show prompt preview
        prompt = OutfitAIEngine.build_fashion_prompt(
            occasion=self.selected_occasion.get(),
            fashion_style=self.selected_style.get(),
            clothing_type=self.selected_clothing.get(),
            color_name=self.selected_color.get(),
            color_hex=self.selected_color_hex.get(),
            accessories=acc_list,
        )
        self.last_generated_prompt = prompt

        self.prompt_textbox.config(state=tk.NORMAL)
        self.prompt_textbox.delete("1.0", tk.END)
        self.prompt_textbox.insert(tk.END, prompt)
        self.prompt_textbox.config(state=tk.DISABLED)

    # ----------------------------------------------------------------------------------
    # Runway Showcase Visual States (Placeholder, Loading & Error Rendering)
    # ----------------------------------------------------------------------------------
    def _render_placeholder_image(self):
        """
        Creates an elegant fashion-themed placeholder graphic with Pillow
        and displays it in the runway viewport before the first generation.
        """
        width, height = 460, 560
        img = Image.new("RGB", (width, height), color=THEME["bg_subcard"])
        draw = ImageDraw.Draw(img)

        # Soft decorative lavender borders
        draw.rectangle([10, 10, width - 10, height - 10], outline=THEME["border"], width=2)
        draw.rectangle([16, 16, width - 16, height - 16], outline="#FFFFFF", width=1)

        # Stylized mannequin silhouette
        center_x = width // 2
        draw.arc([center_x - 16, 170, center_x + 16, 202], start=180, end=360, fill=THEME["primary"], width=3)
        draw.polygon(
            [(center_x, 202), (center_x - 90, 240), (center_x + 90, 240)],
            outline=THEME["primary"],
            fill=THEME["primary_light"]
        )
        draw.line([(center_x - 45, 240), (center_x - 55, 330)], fill=THEME["primary"], width=2)
        draw.line([(center_x + 45, 240), (center_x + 55, 330)], fill=THEME["primary"], width=2)
        draw.line([(center_x - 55, 330), (center_x - 20, 390)], fill=THEME["primary"], width=2)
        draw.line([(center_x + 55, 330), (center_x + 20, 390)], fill=THEME["primary"], width=2)

        # Instructional text
        try:
            font_title = ImageFont.truetype("segoeui.ttf", 20)
            font_sub = ImageFont.truetype("segoeui.ttf", 13)
        except Exception:
            font_title = ImageFont.load_default()
            font_sub = ImageFont.load_default()

        draw.text((center_x, 420), "AI Fashion Runway Viewport", fill=THEME["primary_dark"], font=font_title, anchor="mm")
        draw.text((center_x, 452), "Customize your choices on the left and click", fill=THEME["text_muted"], font=font_sub, anchor="mm")
        draw.text((center_x, 474), "'Generate My Outfit' to view the model.", fill=THEME["text_muted"], font=font_sub, anchor="mm")

        self._display_pil_image(img)

    def _render_loading_image(self, occasion: str, style: str, clothing: str, color_name: str):
        """
        Displays an inline loading card inside the Runway Showcase while generating.
        Ensures the user receives immediate feedback directly inside the viewport.
        """
        width, height = 460, 560
        img = Image.new("RGB", (width, height), color="#FAF8F5")
        draw = ImageDraw.Draw(img)

        # Decorative border
        draw.rectangle([12, 12, width - 12, height - 12], outline=THEME["primary"], width=2)
        draw.rectangle([20, 20, width - 20, height - 20], fill=THEME["bg_subcard"], outline=THEME["border"])

        center_x = width // 2

        try:
            font_head = ImageFont.truetype("segoeui.ttf", 22)
            font_mid = ImageFont.truetype("segoeui.ttf", 14)
            font_small = ImageFont.truetype("segoeui.ttf", 12)
        except Exception:
            font_head = ImageFont.load_default()
            font_mid = ImageFont.load_default()
            font_small = ImageFont.load_default()

        # Center animated-style card
        draw.text((center_x, 180), "✦ Generating Your Look ✦", fill=THEME["primary_dark"], font=font_head, anchor="mm")
        draw.text((center_x, 225), "Cloudflare Workers AI: FLUX.1 Schnell", fill=THEME["primary"], font=font_mid, anchor="mm")
        draw.text((center_x, 270), f"Synthesizing {color_name} {clothing}", fill=THEME["text_dark"], font=font_mid, anchor="mm")
        draw.text((center_x, 300), f"Aesthetic: {style}  •  Occasion: {occasion}", fill=THEME["text_muted"], font=font_small, anchor="mm")
        draw.text((center_x, 360), "Rendering high-fashion editorial photography...", fill=THEME["primary_dark"], font=font_small, anchor="mm")
        draw.text((center_x, 385), "Please wait a few seconds...", fill=THEME["text_muted"], font=font_small, anchor="mm")

        self._display_pil_image(img)

    def _render_error_image(self, error_message: str):
        """
        Displays an inline error card inside the Runway Showcase if generation fails.
        Eliminates intrusive popups while clearly presenting the issue to the user.
        """
        width, height = 460, 560
        img = Image.new("RGB", (width, height), color="#FFF9F9")
        draw = ImageDraw.Draw(img)

        draw.rectangle([12, 12, width - 12, height - 12], outline=THEME["status_err"], width=2)
        draw.rectangle([20, 20, width - 20, height - 20], fill="#FFFFFF", outline="#FFCDD2")

        center_x = width // 2

        try:
            font_head = ImageFont.truetype("segoeui.ttf", 20)
            font_msg = ImageFont.truetype("segoeui.ttf", 12)
        except Exception:
            font_head = ImageFont.load_default()
            font_msg = ImageFont.load_default()

        draw.text((center_x, 160), "⚠️ Generation Notice", fill=THEME["status_err"], font=font_head, anchor="mm")
        
        # Format error message into short lines
        lines = [error_message[i:i+45] for i in range(0, min(len(error_message), 180), 45)]
        y = 210
        for line in lines:
            draw.text((center_x, y), line, fill=THEME["text_dark"], font=font_msg, anchor="mm")
            y += 24

        draw.text((center_x, y + 20), "Please check your network and .env credentials.", fill=THEME["text_muted"], font=font_msg, anchor="mm")
        self._display_pil_image(img)

    def _display_pil_image(self, pil_image: Image.Image):
        """
        Resizes and displays a PIL image cleanly inside the image label
        using high-quality Lanczos antialiasing while preserving aspect ratio.
        """
        target_w = 460
        target_h = 560

        img_copy = pil_image.copy()
        img_copy.thumbnail((target_w, target_h), Image.Resampling.LANCZOS)

        self.current_photo_image = ImageTk.PhotoImage(img_copy)
        self.image_label.config(image=self.current_photo_image)

    # ----------------------------------------------------------------------------------
    # Bottom Status Bar
    # ----------------------------------------------------------------------------------
    def _build_status_bar(self):
        """Builds bottom status message bar informing user of progress and results."""
        status_frame = tk.Frame(self.root, bg=THEME["bg_header"], padx=20, pady=7)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_icon = tk.Label(
            status_frame,
            text="✦",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["bg_header"],
            fg=THEME["primary"],
        )
        self.status_icon.pack(side=tk.LEFT, padx=(0, 6))

        self.status_label = tk.Label(
            status_frame,
            text="Ready to design your outfit. Select options and click 'Generate My Outfit'.",
            font=("Segoe UI", 9),
            bg=THEME["bg_header"],
            fg=THEME["text_dark"],
            anchor="w",
        )
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        credit_tag = tk.Label(
            status_frame,
            text="Powered by Cloudflare Workers AI & FLUX.1 Schnell",
            font=("Segoe UI", 9, "italic"),
            bg=THEME["bg_header"],
            fg=THEME["text_muted"],
        )
        credit_tag.pack(side=tk.RIGHT)

    def _set_status(self, text: str, state: str = "normal"):
        """Updates the status bar text and color indicator."""
        color_map = {
            "normal": (THEME["primary"], THEME["text_dark"]),
            "working": (THEME["status_working"], THEME["status_working"]),
            "success": (THEME["status_ok"], THEME["status_ok"]),
            "error": (THEME["status_err"], THEME["status_err"]),
        }
        icon_color, text_color = color_map.get(state, (THEME["primary"], THEME["text_dark"]))
        self.status_icon.config(fg=icon_color)
        self.status_label.config(text=text, fg=text_color)

    # ----------------------------------------------------------------------------------
    # Background Threaded Generation (Requirement 4 & 5)
    # ----------------------------------------------------------------------------------
    def _start_outfit_generation(self):
        """
        Validates input, displays inline loading state, and launches
        the API call in a background daemon thread to keep Tkinter completely responsive.
        """
        if self.is_generating:
            return

        token, account_id = OutfitAIEngine.get_credentials()
        if not token or not account_id:
            msg = "Missing CLOUDFLARE_API_TOKEN or CLOUDFLARE_ACCOUNT_ID in .env file."
            self._set_status(msg, "error")
            self._render_error_image(msg)
            return

        # Prepare UI for generation
        self.is_generating = True
        self.generate_btn.config(
            state=tk.DISABLED,
            text="⏳ Designing via Cloudflare AI...",
            bg=THEME["border"],
            fg=THEME["text_muted"],
        )
        self.progress_bar.start(10)
        self._set_status("Connecting to Cloudflare Workers AI (@cf/black-forest-labs/flux-1-schnell)... Please wait.", "working")

        # Compile fashion prompt and parameters
        acc_list = []
        if self.acc_handbag.get():
            acc_list.append("Handbag")
        if self.acc_jewelry.get():
            acc_list.append("Jewelry")
        if self.acc_sunglasses.get():
            acc_list.append("Sunglasses")
        if self.acc_heels.get():
            acc_list.append("Heels")

        occasion = self.selected_occasion.get()
        style = self.selected_style.get()
        clothing = self.selected_clothing.get()
        color_name = self.selected_color.get()
        color_hex = self.selected_color_hex.get()

        prompt = OutfitAIEngine.build_fashion_prompt(
            occasion=occasion,
            fashion_style=style,
            clothing_type=clothing,
            color_name=color_name,
            color_hex=color_hex,
            accessories=acc_list,
        )

        # Display inline loading indicator inside Runway Showcase
        self._render_loading_image(occasion, style, clothing, color_name)

        # Launch background worker thread
        thread = threading.Thread(
            target=self._generation_worker,
            args=(prompt,),
            daemon=True,
        )
        thread.start()

    def _generation_worker(self, prompt: str):
        """
        Worker function executed inside background thread.
        Calls Cloudflare Workers AI REST API and returns result to main thread.
        """
        try:
            image = OutfitAIEngine.generate_image(prompt=prompt)
            # Route success back to main thread safely
            self.root.after(0, self._on_generation_success, image)
        except Exception as exc:
            # Route failure back to main thread safely
            self.root.after(0, self._on_generation_failure, str(exc))

    def _on_generation_success(self, image: Image.Image):
        """
        Main thread callback when image generation succeeds.
        Replaces loading indicator with generated image. NO separate popup window.
        """
        self.current_pil_image = image
        self._display_pil_image(image)

        # Enable save button
        self.save_btn.config(state=tk.NORMAL)

        # Reset button & progress
        self.progress_bar.stop()
        self.generate_btn.config(
            state=tk.NORMAL,
            text="✨ Generate My Outfit ✨",
            bg=THEME["primary"],
            fg=THEME["text_light"],
        )
        self.is_generating = False

        self.api_status_badge.config(
            text="Model: FLUX.1 Schnell | Cloudflare AI: Active",
            fg=THEME["status_ok"],
        )
        self._set_status("✨ Real fashion outfit successfully generated by Cloudflare Workers AI FLUX.1 Schnell!", "success")

    def _on_generation_failure(self, error_message: str):
        """
        Main thread callback when image generation fails.
        Displays error inline inside status bar and Runway Showcase. NO separate popup window.
        """
        self.progress_bar.stop()
        self.generate_btn.config(
            state=tk.NORMAL,
            text="✨ Generate My Outfit ✨",
            bg=THEME["primary"],
            fg=THEME["text_light"],
        )
        self.is_generating = False

        self.api_status_badge.config(
            text="Model: FLUX.1 Schnell | Cloudflare AI: Request Failed",
            fg=THEME["status_err"],
        )
        self._set_status(f"Generation error: {error_message}", "error")
        self._render_error_image(error_message)

    # ----------------------------------------------------------------------------------
    # Utility Actions: Save Image & Copy Prompt
    # ----------------------------------------------------------------------------------
    def _save_image_to_file(self):
        """Saves the generated outfit image to a user-chosen local PNG/JPEG file path."""
        if self.current_pil_image is None:
            self._set_status("Please generate an outfit first before saving.", "working")
            return

        file_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save Outfit Image",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg"), ("All Files", "*.*")],
            initialfile=f"outfit_{self.selected_occasion.get().lower().replace(' ', '_')}_{self.selected_clothing.get().lower().replace(' ', '_')}.png"
        )
        if file_path:
            try:
                self.current_pil_image.save(file_path)
                self._set_status(f"Outfit image successfully saved to: {os.path.basename(file_path)}", "success")
            except Exception as e:
                self._set_status(f"Failed to save image: {e}", "error")

    def _copy_prompt_to_clipboard(self):
        """Copies the active AI fashion prompt to the OS clipboard."""
        if self.last_generated_prompt:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_generated_prompt)
            self._set_status("AI Fashion Prompt copied to clipboard!", "normal")


# ======================================================================================
# 4. PROGRAM ENTRY POINT
# ======================================================================================
def main():
    """Initializes and runs the AI Outfit Vision Studio desktop application."""
    root = tk.Tk()
    app = AIOutfitVisionStudioApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
