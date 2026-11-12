# 🍽️ SmartDine — AI-Powered Dining Concierge & Seamless PayPal Table Checkout

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PayPal](https://img.shields.io/badge/Payments-PayPal%20Sandbox-00457C?logo=paypal)](https://developer.paypal.com)
[![Google Gemini](https://img.shields.io/badge/AI-Google%20Gemini%201.5%20Flash-4285F4?logo=google)](https://ai.google.dev/)
[![Render](https://img.shields.io/badge/Backend-Render-46E3B7?logo=render)](https://render.com)
[![Netlify](https://img.shields.io/badge/Frontend-Netlify-00C7B7?logo=netlify)](https://www.netlify.com/)

> **Built for the Global PayPal Hackathon: Build What's Next with PayPal and AI**  
> An intelligent in-restaurant dining system transforming static paper menus into an interactive, budget-aware, AI-concierge experience with instant table-side PayPal checkout.

---

## 🌐 Live Deployments & Demo Links

- **🚀 Live Web App (Customer Experience):** [https://smartdineweb.netlify.app/](https://smartdineweb.netlify.app/)
- **⚡ Backend API (FastAPI on Render):** [https://ai-based-menu-management-system.onrender.com](https://ai-based-menu-management-system.onrender.com)
- **Interactive API Documentation:** [https://ai-based-menu-management-system.onrender.com/docs](https://ai-based-menu-management-system.onrender.com/docs)
- **Table QR Scan Simulation:** [https://smartdineweb.netlify.app/?table_id=1](https://smartdineweb.netlify.app/?table_id=1)

---

## 💡 The Problem & Solution

### The Challenge
When diners visit a restaurant, paper menus lack personalization, real-time availability, nutritional/dietary filtering, and budget guidance. Splitting bills or waiting for waitstaff with a card machine causes friction and delays table turnover.

### The SmartDine Solution
1. **Interactive QR Table Seating:** Diners scan a physical QR stand to instantly open their table's live digital cloche.
2. **AI Dining Concierge:** A RAG-powered culinary expert powered by **Google Gemini 1.5 Flash** that parses natural language cravings (English, Roman Urdu, and typos), respects dietary needs, and explains recommendations with appetizing warmth.
3. **Real-time Budget Guardrails:** Sets a target spending limit per dish or whole meal; alerts diners if selections exceed budget and recommends smart item swaps.
4. **Frictionless Table-side PayPal Checkout:** Native PayPal sandbox integration enabling immediate contactless payment with real-time order creation and server-verified capture.
5. **Live Kitchen Order Tracking:** Real-time progress updates from "In Preparation" to "Dispatched" with server assistance callouts.

---

## 🏗️ Architecture & Technology Stack

```
 ┌─────────────────────────────────────────────────────────────┐
 │                      Customer Web App                       │
 │              React 19 + TypeScript + Vite + Tailwind        │
 │              Hosted on Netlify (PWA-ready mobile UI)        │
 └──────────────────────────────┬──────────────────────────────┘
                                │ HTTPS / REST / JSON
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                    FastAPI Backend Server                   │
 │                     Hosted on Render.com                    │
 ├──────────────────────────────┬──────────────────────────────┤
 │  • Order & Table Lifecycle   │  • Menu & Dynamic Ratings    │
 │  • Budget Optimization Engine│  • PayPal Service Connector  │
 └──────────────┬───────────────┴──────────────┬───────────────┘
                │                              │
                ▼                              ▼
 ┌──────────────────────────────┐ ┌────────────────────────────┐
 │    Google Gemini 1.5 Flash   │ │   PayPal Developer Platform │
 │     AI Dining Concierge      │ │        (Sandbox API)       │
 │   • RAG Context Injection    │ │ • Client SDK Order Create  │
 │   • Roman Urdu / Typo Parsing│ │ • Server Order Capture     │
 │   • Conversational Guardrails│ │ • Real-time Payment Settle │
 └──────────────────────────────┘ └────────────────────────────┘
```

### Core Technologies:
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, Lucide Icons, `@paypal/react-paypal-js`.
- **Backend:** Python 3.11, FastAPI, Uvicorn, Pydantic, Python Dotenv.
- **AI / LLM:** Google Gemini 1.5 Flash via `google-generativeai` with dynamic RAG context injection and grounded prompt synthesis.
- **Payments:** PayPal REST APIs (v2 Orders, capture, and JavaScript SDK).
- **Database:** PostgreSQL (with connection pooling and fallback memory store).

---

## 🤖 AI Dining Concierge (Gemini 1.5 Flash + RAG)

The AI Concierge is not a generic chatbot — it is a **hardened, domain-bounded RAG recommendation engine**:

1. **Natural Language & Transliterated Query Parsing:**
   - **English Cravings:** *"Something creamy with chicken and mild spices"*, *"Best biryani under 500"*.
   - **Roman Urdu / Regional Phrasing:** *"Gosht wala kuch do"* (maps to tender mutton specialties), *"Meetha chahiye"* (maps to desserts like Gulab Jamun/Kheer), *"Pani do"* (maps to purified beverages).
   - **Fuzzy Typo Normalisation:** Tolerates typos like `chiken`, `raice`, `briyani`, `vegitarian` using deterministic synonym maps and difflib similarity algorithms.
2. **Grounded Source Retrieval (RAG):**
   - Injects strictly verified database menu items, price snapshots, spice levels, and customer ratings into the prompt.
   - Prevents hallucinations: Gemini is prohibited from inventing items not present in the current kitchen inventory.
3. **Conversational Guardrails & Edge Cases:**
   - Detects off-topic queries (e.g., *"tell me a joke"*, *"what is the weather"*) and responds with a graceful redirect message explaining its role while showcasing the day's top-rated dishes.
   - Budget edge-case handling: If a budget is too low for matching dishes, it gracefully highlights the best value selections starting from the lowest price point.

---

## 💳 PayPal Integration Highlights

SmartDine integrates PayPal at the core of the dining journey:

1. **Client-side & Server-side Orchestration:**
   - Uses the official `@paypal/react-paypal-js` SDK configured for sandbox currency and client authentication.
   - Fallback architecture: Supports dual path via direct SDK `actions.order.create()` and FastAPI backend `/api/payments/paypal/create-order` + `/capture-order`.
2. **Transparent Dining Accounting:**
   - Calculates item subtotals, standard provincial tax, and service charges.
   - Displays real-time breakdown before launching the PayPal modal.
3. **Post-Payment Lifecycle:**
   - Automatically settles orders upon capture, unlocks post-meal dish rating, and tracks kitchen fulfillment status.

---

## 🚀 Getting Started Locally

### Prerequisites
- Python 3.11+
- Node.js 18+ & npm
- PayPal Developer Sandbox Account ([developer.paypal.com](https://developer.paypal.com))
- Google AI Studio API Key ([aistudio.google.com](https://aistudio.google.com))

### 1. Clone the Repository
```bash
git clone https://github.com/moeedanjum786/AI-based-menu-management-system.git
cd AI-based-menu-management-system
```

### 2. Backend Setup (FastAPI)
```bash
# Create virtual environment
python -m venv venv
# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
```

Ensure your `.env` contains:
```env
PORT=8001
GEMINI_API_KEY=your_gemini_api_key
PAYPAL_CLIENT_ID=your_paypal_sandbox_client_id
PAYPAL_CLIENT_SECRET=your_paypal_sandbox_client_secret
PAYPAL_ENV=sandbox
```

Start the backend:
```bash
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8001 --reload
```
API docs available at: `http://localhost:8001/docs`

---

### 3. Frontend Setup (React Customer UI)
```bash
cd frontend/customer
npm install

# Configure environment variables
# In frontend/customer/.env:
VITE_API_BASE_URL=http://localhost:8001/api
VITE_PAYPAL_CLIENT_ID=your_paypal_sandbox_client_id

# Run local development server
npm run dev
```
Open [http://localhost:5173/?table_id=1](http://localhost:5173/?table_id=1) in your mobile browser view or desktop.

---

## 📁 Repository Structure

```
AI-based-menu-management-system/
├── backend/                  # FastAPI Application
│   └── app/
│       ├── main.py           # Primary REST API endpoints
│       └── services/
│           ├── ai_concierge.py    # RAG Recommendation Engine & Guardrails
│           └── paypal_service.py  # PayPal SDK & REST API integration
├── frontend/
│   └── customer/             # Modern React 19 Customer Web App
│       ├── src/
│       │   ├── components/   # Header, AIChatbotModal, DishCard, FloatingCart
│       │   ├── context/      # Cart, Table, and Toast state providers
│       │   ├── pages/        # Menu, Detail, Cart, Checkout, PayPal, Tracking
│       │   └── services/     # Typed API & PayPal connectors
│       ├── package.json
│       └── vite.config.ts
├── database/                 # PostgreSQL schema and initialization
├── static/                   # Authentic food photography and branding assets
├── utils/                    # Budget math and QR generator scripts
├── LICENSE                   # Open Source MIT License
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

---

## 👥 Hackathon Submission Checklist

- [x] **Meaningful PayPal Integration:** Verified sandbox checkout & order creation flow.
- [x] **Meaningful AI Integration:** Grounded Gemini 1.5 Flash RAG Concierge with Roman Urdu & typo support.
- [x] **Functional Live Demo:** Publicly accessible on Netlify & Render.
- [x] **Public Open Source License:** MIT License file present.
- [x] **Setup & Architecture Documentation:** Complete step-by-step instructions provided.

---

## 📄 License
This project is open-source under the terms of the [MIT License](LICENSE).
