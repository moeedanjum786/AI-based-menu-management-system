# 🍽️ Smart Menu System

AI-Powered Smart Menu & Order Management System for Pakistani Restaurant Chains

## Brand and Menu Images

- The SmartDine logo lives in `static/branding/smart-dine-logo.jpeg`.
- Store menu photography in `static/menu_items/`, separate from branding and QR codes.
- Name each image from its menu item using lowercase words separated by hyphens, for example `chicken-biryani.webp`. The app checks `.webp`, `.jpg`, `.jpeg`, then `.png` when `image_url` is empty. A URL or repository-relative path in `menu_items.image_url` takes precedence.
- Prefer WebP at a consistent 4:3 crop (around 1200 x 900 pixels) to keep the menu quick on mobile. Use real restaurant photography where possible; generated images should accurately represent the dish and serving size. Keep the license/source record outside the public image folder.

For a coherent generated set, work from the current menu item names and descriptions in `database/init_db.py`. Use one shared art direction and camera setup, then generate one image per item with only the dish, garnish, and serving vessel changing. A useful prompt template is: “Photorealistic restaurant menu photograph of [dish and description], served as a realistic [portion] in [dishware], appetizing natural texture, warm ivory tabletop, soft daylight, deep green and muted gold styling accents, overhead three-quarter angle, no text, no logo, 4:3 landscape.” Review each image against the actual recipe before publishing it. The current database has 34 available items, so add one matching image per available item before expecting every card and cart row to show a photo.

To generate a WebP for every available item from the configured PostgreSQL database with Gemini, set a Google AI Studio API key in the shell (do not commit it), then run:

```bash
./venv/bin/pip install -r requirements-image-generation.txt
export GOOGLE_API_KEY="your-google-api-key"
./venv/bin/python utils/generate_menu_images.py --provider gemini --limit 2
./venv/bin/python utils/generate_menu_images.py --provider gemini
```

This uses Gemini 3.1 Flash Image at 1K resolution and writes optimized 1200 x 900 WebP files to `static/menu_items/`. Existing files are skipped; pass `--overwrite` to regenerate them. Gemini currently does not include image output in the free API tier: its listed 1K price is about $0.067/image, or approximately $2.28 for 34 dishes, subject to current pricing, taxes, and account limits. A cheaper model is available with `--model gemini-3.1-flash-lite-image` (about $0.0336 per 1K image in the current price list).

The OpenAI provider remains available with `export OPENAI_API_KEY="your-api-key"` followed by `./venv/bin/python utils/generate_menu_images.py --provider openai`. If you need zero API spend, run an open model locally with ComfyUI (for example SDXL) and place the approved output files in `static/menu_items/`; local generation has no per-image API charge but requires compatible hardware and setup. Generated or sourced menu photos should be checked against the actual recipe before use. The app automatically finds files by slug and displays them in menu cards and cart rows.

## 👥 Team Members
- Partner 1: [Your Name]
- Partner 2: [Partner Name]

## 🚀 Setup Instructions

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Git

### Installation

1. **Clone repository**
   ```bash
   git clone https://github.com/YOUR-USERNAME/smart-menu-system.git
   cd smart-menu-system

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Mac/Linux

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt

4. **Create .env file**
   ```bash
   Copy .env.example and rename to .env
   Update with your PostgreSQL password

5. **Initialize database**
   ```bash
   python database/init_db.py

6. **Generate QR codes**
   ```bash
   python utils/qr_generator.py

7. **Run application**
   ```bash
   streamlit run app/customer_menu.py

8. **Regenerating QR codes with ngrok URL**
   ```bash
   bash start_ngrok.sh
   python regen_qr.py https://example.ngrok-free.app