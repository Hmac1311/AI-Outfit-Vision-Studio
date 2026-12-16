# AI Outfit Vision Studio

**Designed & developed by [Heeba Charaniya](https://github.com/Hmac1311)**

**Where artificial intelligence meets fashion.**

[Live Demo](https://ai-outfit-vision-studio.onrender.com) · [Features](#features) · [Architecture](#system-architecture) · [Local Setup](#local-setup) · [Developer](#developer)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![Cloudflare Workers AI](https://img.shields.io/badge/Cloudflare%20Workers%20AI-F38020?logo=cloudflare&logoColor=white) ![FLUX.1 Schnell](https://img.shields.io/badge/FLUX.1-Schnell-7E57C2) ![Render](https://img.shields.io/badge/Hosted%20on-Render-46E3B7?logo=render&logoColor=black)

## Live Demo

**[Launch AI Outfit Vision Studio →](https://ai-outfit-vision-studio.onrender.com)**

The web application is deployed on Render. The live studio is currently an access-code-protected preview to preserve the shared AI quota. The application screenshot below is available to everyone. Free-tier hosting may take time to wake after inactivity.

![AI Outfit Vision Studio web interface with Emerald Luxe outfit and styling controls](docs/images/studio-preview.png)

*Actual local web application preview with a Cloudflare-generated fashion editorial.*

## About the Project

Bridging human intent and machine creativity, AI Outfit Vision Studio is an end-to-end generative AI platform that transforms structured user preferences into photorealistic fashion experiences. Its architecture orchestrates dynamic prompt engineering, RESTful API integration, cloud-based model inference and interactive image rendering through a seamless, human-centered interface.

Built with Python, Streamlit, Cloudflare Workers AI and FLUX.1 Schnell, the platform explores the intersection of intelligent software engineering and digital commerce, with potential applications in personalized fashion discovery, virtual styling and AI-driven retail experiences.

## Features

- **Prompt-free customization:** Choose from 5 occasions, 5 fashion aesthetics, 4 garment types, 8 curated color swatches and 4 accessory toggles.
- **Context-aware prompt synthesis:** Convert structured preferences into detailed editorial prompts, adapting the setting, garment, palette and accessories to the selected occasion.
- **Generative image inference:** Invoke Black Forest Labs' FLUX.1 Schnell model through the Cloudflare Workers AI REST API using four configured inference steps.
- **Interactive runway showcase:** Preview generated imagery, inspect the styling summary and prompt, regenerate looks and download PNG images.
- **Session-state management:** Retain the last generated image and its original styling metadata when selections change.
- **Desktop and web interfaces:** Preserve the original Tkinter application alongside the Streamlit browser experience.
- **Operational safeguards:** Environment-based credential configuration, optional access-code protection, a per-session generation cooldown, request timeouts and user-friendly error messages.

### Customization options

| Control | Available selections |
|---|---|
| Occasion | Casual, Party, Wedding, Formal, Date Night |
| Fashion aesthetic | Streetwear, Minimalist, Elegant, Vintage, Chic |
| Garment | Dress, Two-piece Set, Suit, Casual Outfit |
| Color palette | Lavender Mist, Blush Rose, Emerald Luxe, Midnight Noir, Pearl Ivory, Royal Sapphire, Champagne Gold, Terracotta |
| Accessories | Handbag, Jewelry, Sunglasses, Heels (independent toggles) |

### How to use the studio

1. Select an occasion, fashion aesthetic and garment.
2. Choose a color swatch and any combination of accessories.
3. Click **Generate My Outfit**. The engine builds the editorial prompt and sends an authenticated inference request to Cloudflare.
4. Explore the result in the Runway Showcase, review the styling summary and expand the AI fashion prompt.
5. Download the generated image as a PNG or regenerate the look.

The original desktop version also provides an inline progress indicator, a prompt-copy button, a Save Outfit action and background threading to keep the Tkinter interface responsive during API requests. Images are displayed inside the existing window rather than in separate popups.

## System Architecture

```mermaid
flowchart TD
    A[Structured styling selections] --> B[Streamlit web interface]
    B --> C[Python AI engine]
    C --> D[Context-aware prompt synthesis]
    D --> E[Cloudflare Workers AI REST API]
    E --> F[FLUX.1 Schnell inference]
    F --> G[Image decoding with Pillow]
    G --> H[Session state and runway showcase]
    H --> I[Image preview and PNG download]
```

The browser interface (`web_app.py`) and AI engine (`ai_engine.py`) are separated so prompt construction and image generation can be reused independently of the web UI. The original Tkinter application (`app.py`) is retained as a standalone implementation. Model inference is handled by Cloudflare rather than the Render hosting server. The engine supports image responses and base64-encoded image payloads, and handles authentication failures, request timeouts and provider usage-limit errors.

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Application | Python | Core logic and orchestration |
| Web UI | Streamlit, HTML, CSS | Interactive styling experience |
| Desktop UI | Tkinter | Original desktop application |
| AI model | FLUX.1 Schnell | Text-to-image generation |
| Cloud AI | Cloudflare Workers AI | Remote model inference |
| API integration | Requests | Authenticated REST requests |
| Image processing | Pillow | Image decoding and PNG output |
| Configuration | python-dotenv, environment variables | Local and hosted credential configuration |
| Version control | Git, GitHub | Source control and project history |
| Deployment | Render | Cloud web hosting |

## Project Structure

```text
AI-Outfit-Vision-Studio/
├── .streamlit/
│   └── config.toml          # Web application theme
├── docs/
│   └── images/
│       └── studio-preview.png
├── ai_engine.py             # Headless prompt and image generation engine
├── web_app.py               # Streamlit web application
├── app.py                   # Original Tkinter desktop application
├── test_cloudflare_image.py # Cloudflare integration test script
├── test_gemini_image.py     # Earlier Gemini experiment
├── .env.example             # Environment configuration template
├── .gitignore               # Excludes local credentials and private files
├── requirements.txt         # Python dependencies
└── README.md
```

## Local Setup

Prerequisites: Python and a Cloudflare account with Workers AI access and a suitable API token. The web application was developed locally using Python 3.14 and Streamlit 1.68.

**1. Clone the repository and install dependencies.**

```bash
git clone https://github.com/Hmac1311/AI-Outfit-Vision-Studio.git
cd AI-Outfit-Vision-Studio
python -m pip install -r requirements.txt
```

On Windows, use `py` instead of `python` if required.

**2. Configure your own credentials.**

Create a local `.env` file using `.env.example` as a reference. Set the following variables with your own values:

```dotenv
CLOUDFLARE_API_TOKEN=your_own_api_token
CLOUDFLARE_ACCOUNT_ID=your_own_account_id
```

Never commit real credentials. For a protected hosted preview, set `STUDIO_ACCESS_CODE` to a strong secret in the hosting environment. The access code is optional for local development.

**3. Launch the browser version.**

```bash
python -m streamlit run web_app.py
```

Open `http://localhost:8501`.

**4. Launch the desktop version (optional).**

```bash
python app.py
```

The desktop version requires a graphical environment with Tkinter installed. The original desktop project targeted Windows 10/11 and Python 3.10+.

**5. Verify the Cloudflare integration (optional).**

```bash
python test_cloudflare_image.py
```

The original diagnostic script sends a real inference request and saves a successful result as `cloudflare_test.png`. This consumes part of your own Workers AI quota. Run it locally and avoid sharing diagnostic output that might contain account or credential information.

## Security and Deployment

- API calls are performed server-side. Cloudflare credentials are loaded from environment variables, not exposed in the browser interface.
- Local `.env` and Streamlit secrets files are excluded from Git. Git history was scanned locally using Gitleaks; no credential leaks were detected at the time of the audit.
- The deployment uses Render environment variables and Cloudflare Workers Free. AI generation remains subject to provider usage limits.
- The current access-code gate and 10-second per-session cooldown are basic preview safeguards, not a global rate limiter.

Render build command:

```bash
pip install -r requirements.txt
```

Render start command:

```bash
streamlit run web_app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true
```

## Future Directions

- Public browsing with controlled image generation and shared quota management.
- A curated gallery of example fashion editorials.
- Expanded styling options and richer personalization.

## Developer

**Heeba Charaniya**  
Computer Science · University of North Texas  
[GitHub Profile](https://github.com/Hmac1311)

Originally developed for Software Development for AI (CSCE 3214), then extended into a deployed, browser-based portfolio application.

Fashion imagery generated by the application represents AI visualizations, not photographs of actual products.

© 2026 Heeba Charaniya. All rights reserved.
