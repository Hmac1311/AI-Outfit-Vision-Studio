# AI Outfit Vision Studio — Created by Heeba Charaniya
### Software Development for AI — Project 3 Assignment

---

## 🌟 Overview

**AI Outfit Vision Studio** is a Python desktop application built with **Tkinter** and **Cloudflare Workers AI REST API** using the state-of-the-art **FLUX.1 Schnell** model (`@cf/black-forest-labs/flux-1-schnell`). Designed with a modern, high-fashion aesthetic featuring a **lavender, cream, and white** color palette, the application allows users to curate bespoke outfits using interactive visual controls.

When the user clicks **"✨ Generate My Outfit ✨"**, the application translates their selections into a detailed fashion editorial prompt, securely contacts Cloudflare Workers AI in a background worker thread, generates a full-body image of a fashion model showcasing the complete ensemble, and displays the image directly inside the existing Runway Showcase viewport alongside a visual summary of the chosen styling options—with **no external popups or extra windows**.

---

## 🎨 Application Features & Highlights

1. **Prominent Branding**:
   - Header prominently displays `"AI Outfit Vision Studio — Created by Heeba Charaniya"` with course attribution.

2. **Luxury Fashion GUI Theme**:
   - Palette: Soft lavender (`#7E57C2`, `#EDE7F6`), warm delicate cream (`#FAF8F5`), and crisp clean white (`#FFFFFF`).
   - Clean card-based visual hierarchy, rounded styling, and high-contrast readable typography.

3. **Interactive, Non-Text Customization Inputs**:
   - **Occasion Dropdown**: Casual, Party, Wedding, Formal, Date Night
   - **Fashion Style Dropdown**: Streetwear, Minimalist, Elegant, Vintage, Chic
   - **Clothing Type Dropdown**: Dress, Two-piece Set, Suit, Casual Outfit
   - **Clickable Color Swatches**: Interactive circular palette featuring Lavender Mist, Blush Rose, Emerald Luxe, Midnight Noir, Pearl Ivory, Royal Sapphire, Champagne Gold, and Terracotta. Selected swatch highlights with an active halo ring and checkmark.
   - **Accessory Checkboxes**: Handbag, Jewelry, Sunglasses, Heels with clear visual toggle indicators.

4. **Detailed Prompt Translation**:
   - Automatically translates user selections into rich fashion editorial photography prompts (e.g., Vogue cover style, 8k resolution, photorealistic fabric drapery, studio lighting, head-to-toe full-body model posing).

5. **Cloudflare Workers AI REST API (`@cf/black-forest-labs/flux-1-schnell`)**:
   - Direct REST API communication using the Python `requests` library.
   - High-performance, photorealistic image synthesis powered by FLUX.1 Schnell.
   - Asynchronous background threading (`threading.Thread`) guarantees the Tkinter UI stays fluid, responsive, and never freezes during API requests.

6. **Single-Window In-App Experience (No Popups)**:
   - High-quality image display powered by **Pillow (PIL)** with smooth Lanczos antialiasing.
   - Directly replaces the inline loading state with the generated image inside the Runway Showcase.
   - Displays dynamic summary badges for Occasion, Style, Garment Type, Palette, and Accessories.
   - Includes an AI Fashion Prompt inspector with a one-click **"Copy"** button.
   - Includes a **"Save Outfit"** button to export generated images as PNG files.

7. **Live Status & Progress Indicator**:
   - Dynamic status label, inline viewport notices, and animated indeterminate progress bar informing the user during generation, upon completion, or in case of errors.

8. **Secure Credential Handling**:
   - Reads `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` securely from the `.env` file via `python-dotenv`.
   - Never hard-codes or prints secret keys in source code or terminal output.
   - `.env` is excluded from version control via `.gitignore`.

9. **Beginner-Friendly Code Architecture**:
   - Clean, modular object-oriented structure with extensive inline comments explaining Tkinter layouts, callbacks, threading, and API communication.

---

## 📁 Project Structure

```text
ai_outfit_vision_studio/
├── app.py                     # Main desktop application (GUI, Cloudflare AI Engine, Styling)
├── test_cloudflare_image.py   # Standalone diagnostic test script for Cloudflare Workers AI
├── requirements.txt           # Python dependencies (requests, pillow, python-dotenv)
├── .env                       # Private API credentials (CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID)
├── .env.example               # Environment variable template
├── .gitignore                 # Excludes .env and Python bytecode from Git
└── README.md                  # Complete setup, running, and user guide
```

---

## 🛠️ Prerequisites

- **Operating System**: Windows 10 or Windows 11
- **Python**: Version 3.10+ (with Tkinter included)
- **Editor**: Visual Studio Code (VS Code)
- **Cloudflare Workers AI**: API Token and Account ID

---

## 🚀 Setup & Running in VS Code on Windows

### Step 1: Open the Project in VS Code
1. Launch **Visual Studio Code**.
2. Click **File** > **Open Folder...** (or press `Ctrl + K, Ctrl + O`).
3. Select the project folder:
   ```text
   C:\Users\Owner\.gemini\antigravity\scratch\ai_outfit_vision_studio
   ```

---

### Step 2: Open PowerShell Terminal in VS Code
1. Open the terminal with `Ctrl + ` ` (or **Terminal** > **New Terminal**).
2. Confirm the terminal prompt is in the project directory.

---

### Step 3: Install Dependencies
Install all required libraries using `pip`:
```powershell
pip install -r requirements.txt
```
This installs:
- `requests` (for Cloudflare Workers AI REST API)
- `pillow` (for image decoding, resizing, and Tkinter display)
- `python-dotenv` (for loading `.env` configuration)

---

### Step 4: Verify Environment Configuration
Ensure your `.env` file contains your Cloudflare credentials:
```env
CLOUDFLARE_API_TOKEN=your-token-here
CLOUDFLARE_ACCOUNT_ID=your-account-id-here
```

To run the automated diagnostic test script:
```powershell
python test_cloudflare_image.py
```
This confirms both credentials, sends a test request to FLUX.1 Schnell, and saves `cloudflare_test.png`.

---

### Step 5: Run the Desktop Application
Launch the application:
```powershell
python app.py
```

The **AI Outfit Vision Studio** window will open!

---

## 👗 How to Use the Studio

1. **Choose an Occasion**:
   Select from *Casual, Party, Wedding, Formal,* or *Date Night*.

2. **Select a Fashion Style**:
   Select from *Streetwear, Minimalist, Elegant, Vintage,* or *Chic*.

3. **Select Clothing Type**:
   Choose *Dress, Two-piece Set, Suit,* or *Casual Outfit*.

4. **Pick a Color Swatch**:
   Click any of the 8 circular fashion swatches (*Lavender Mist, Blush Rose, Emerald Luxe, Midnight Noir, Pearl Ivory, Royal Sapphire, Champagne Gold, Terracotta*). The active halo checkmark updates immediately.

5. **Choose Accessories**:
   Check any combination of *Handbag, Jewelry, Sunglasses,* or *Heels*.

6. **Click "✨ Generate My Outfit ✨"**:
   - The Runway Showcase displays an inline loading state.
   - The progress bar animates while Cloudflare Workers AI generates the image in the background.
   - The photorealistic model appears directly inside the Runway Showcase viewport.

7. **Save Your Outfit**:
   - Click **"💾 Save Outfit"** to export the high-resolution PNG image to your computer.
   - Click **"📋 Copy"** to copy the prompt to your clipboard.

---

### Author
**Heeba Charaniya**  
*Software Development for AI — Project 3*
