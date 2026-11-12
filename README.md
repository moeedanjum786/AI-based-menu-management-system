# 🍽️ SmartDine — AI Dining Concierge & Contactless PayPal Table Checkout

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PayPal](https://img.shields.io/badge/Payments-PayPal%20Sandbox-00457C?logo=paypal)](https://developer.paypal.com)
[![Google Gemini](https://img.shields.io/badge/AI-Google%20Gemini%201.5%20Flash-4285F4?logo=google)](https://ai.google.dev/)
[![Render](https://img.shields.io/badge/Backend-Render-46E3B7?logo=render)](https://render.com)
[![Netlify](https://img.shields.io/badge/Frontend-Netlify-00C7B7?logo=netlify)](https://www.netlify.com/)
[![React](https://img.shields.io/badge/Frontend-React%2019%20%2B%20TypeScript-61DAFB?logo=react)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20(Python)-009688?logo=fastapi)](https://fastapi.tiangolo.com/)

> **Submitted to the Global PayPal Hackathon: Build What's Next with PayPal and AI**  
> An intelligent in-restaurant dining system that transforms physical paper menus into an interactive, budget-aware, AI-concierge experience with instant table-side PayPal checkout.

---

## 🌐 Live Deployments & Demo Links

Judges and reviewers can immediately explore the live, fully functional application without local installation:

- **🚀 Live Customer Web Application:** [https://smartdineweb.netlify.app/](https://smartdineweb.netlify.app/)
- **📱 Table QR Scan Simulation (Table 1):** [https://smartdineweb.netlify.app/?table_id=1](https://smartdineweb.netlify.app/?table_id=1)
- **⚡ Backend REST API (Render):** [https://ai-based-menu-management-system.onrender.com](https://ai-based-menu-management-system.onrender.com)
- **📖 Interactive API Swagger Docs:** [https://ai-based-menu-management-system.onrender.com/docs](https://ai-based-menu-management-system.onrender.com/docs)
- **📂 Public GitHub Repository:** [https://github.com/moeedanjum786/AI-based-menu-management-system](https://github.com/moeedanjum786/AI-based-menu-management-system)

---

## 💡 The Problem & The SmartDine Solution

### The Problem
Traditional dining experiences suffer from critical friction points:
1. **Static Menus with Zero Personalization:** Paper menus cannot answer dietary questions, accommodate spice tolerances, or recommend pairings based on diner preferences.
2. **Bill Shock & Lack of Budget Controls:** Diners frequently exceed their intended budget because paper menus do not calculate running taxes, service charges, or affordable alternatives.
3. **Payment Bottlenecks:** Waiting 10–15 minutes for waitstaff to bring physical bills and POS terminals delays table turnover and frustrates guests.

### The Solution: SmartDine
SmartDine replaces the paper menu with a digital cloche experience:
- **Instant Table-Side Access:** Diners scan a physical QR stand to open their designated table without downloading an app.
- **AI Dining Concierge:** Powered by **Google Gemini 1.5 Flash** with custom RAG context grounding, understanding multi-lingual queries (English & Roman Urdu) with conversational guardrails.
- **Dynamic Real-Time Budgeting:** Live budget tracker alerts diners when exceeding targets and suggests smart item alternatives.
- **Table-Side PayPal Checkout:** Frictionless PayPal sandbox payment directly on the diner's phone with instant kitchen dispatch.
- **Live Kitchen Tracking & Verified Ratings:** Real-time progress updates with post-meal rating submission.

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

| Component | Technology | Description |
|---|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS (v4) | Responsive mobile-first PWA interface |
| **Backend** | Python 3.11, FastAPI, Uvicorn, Pydantic | Asynchronous REST backend API |
| **Payments** | PayPal Developer Platform (Sandbox SDK & REST v2) | Table-side digital checkout & order settlement |
| **AI / LLM** | Google Gemini 1.5 Flash (`google-generativeai`) | Grounded RAG dining recommendation engine |
| **Database** | PostgreSQL 15+, Psycopg2 Connection Pool | Relational order, menu, table, and review store |
| **Cloud Hosting** | Netlify (Frontend) & Render (Backend) | Globally distributed CDN & cloud API hosting |

---

## 🤖 AI Dining Concierge (Gemini 1.5 Flash + RAG)

The AI Concierge is an enterprise-grade, domain-bounded RAG recommendation engine:

### 1. Multi-Lingual & Typo Tolerance
- **English Cravings:** *"Something creamy with chicken and mild spices"*, *"Best biryani under 500"*.
- **Roman Urdu / Regional Phrasing:**
  - `"Gosht wala kuch do"` → accurately maps to tender mutton specialties (*Mutton Karahi*).
  - `"Meetha chahiye"` / `"mitha"` → maps to traditional desserts (*Gulab Jamun*, *Kheer*).
  - `"Pani do"` / `"cold drink"` → maps to refreshments (*Mineral Water*, *Mint Margarita*).
- **Fuzzy Spelling Normalisation:** Tolerates phonetic typos (`raice` → `rice`, `chiken` → `chicken`, `briyani` → `biryani`, `vegitarian` → `vegetarian`) via O(1) synonym mapping and `difflib` similarity algorithms.

### 2. Strict RAG Grounding & Zero Hallucination
- Only database menu items, live prices, spice levels, and customer ratings are injected into the context.
- Gemini is prohibited from inventing items not present in the current kitchen inventory.

### 3. Conversational Guardrails
- Distinguishes food cravings from conversational greetings or out-of-scope prompts (*"tell me a joke"*, *"what is the weather"*).
- Gracefully redirects the diner explaining its role, and presents today's top-rated dishes as recommendations.

---

## 💳 PayPal Integration Highlights

SmartDine integrates PayPal directly into the table dining flow:

1. **Client & Server Dual-Path Orchestration:**
   - Client-side integration using `@paypal/react-paypal-js` for immediate sandbox payment modal execution.
   - Server-side REST endpoints (`/api/payments/paypal/create-order` and `/api/payments/paypal/capture-order`) for verified backend capture.
2. **Transparent Billing:**
   - Real-time computation of item subtotals, standard provincial tax, and service charges before opening PayPal.
3. **Automated Order Dispatch:**
   - Once payment is captured, orders automatically transition from pending to kitchen fulfillment (`IN KITCHEN PREPARATION`).

---

## 🛠️ Step-by-Step Local Setup & Execution Guide

Follow these instructions to run the full stack locally:

### Prerequisites
- **Python 3.11+** installed ([python.org](https://python.org))
- **Node.js 18+ & npm** installed ([nodejs.org](https://nodejs.org))
- **Git** installed ([git-scm.com](https://git-scm.com))
- **PayPal Developer Account** with a Sandbox App Client ID ([developer.paypal.com](https://developer.paypal.com))
- **Google AI Studio API Key** ([aistudio.google.com](https://aistudio.google.com))

---

### Step 1: Clone the Repository
```bash
git clone https://github.com/moeedanjum786/AI-based-menu-management-system.git
cd AI-based-menu-management-system
```

---

### Step 2: Backend Setup (FastAPI)

1. **Create and activate a virtual environment:**
   ```bash
   # Windows (PowerShell):
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # macOS / Linux:
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables:**
   Create a `.env` file in the project root directory:
   ```env
   PORT=8001
   GEMINI_API_KEY=your_gemini_api_key_here
   PAYPAL_CLIENT_ID=your_paypal_sandbox_client_id_here
   PAYPAL_CLIENT_SECRET=your_paypal_sandbox_client_secret_here
   PAYPAL_ENV=sandbox

   # Optional: Database configuration (uses in-memory fallback if unset)
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=smartdine_db
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password
   ```

4. **Start the FastAPI backend server:**
   ```bash
   python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8001 --reload
   ```
   - API Running at: `http://localhost:8001`
   - Interactive Swagger API Documentation: `http://localhost:8001/docs`

---

### Step 3: Frontend Setup (React Customer UI)

1. **Open a new terminal window and navigate to the frontend directory:**
   ```bash
   cd frontend/customer
   ```

2. **Install Node packages:**
   ```bash
   npm install
   ```

3. **Configure Frontend Environment Variables:**
   Ensure `frontend/customer/.env` contains:
   ```env
   VITE_API_BASE_URL=http://localhost:8001/api
   VITE_PAYPAL_CLIENT_ID=your_paypal_sandbox_client_id_here
   ```

4. **Launch the development server:**
   ```bash
   npm run dev
   ```

5. **Open in Browser:**
   Visit: `http://localhost:5173/?table_id=1`  
   *(Tip: Press `F12` and toggle the device toolbar to iPhone/Android view for the optimal mobile dining experience).*

---

## 🧪 Testing Guide for Judges

| Test Scenario | Action / Input | Expected Result |
|---|---|---|
| **QR Table Check-In** | Open `/?table_id=1` | Automatically recognizes Table 1, skips manual entry, and shows active server |
| **English AI Craving** | Type: *"Something spicy with chicken"* in AI Concierge | Recommends *Chicken Karahi* / *Chicken Biryani* with spice notes |
| **Roman Urdu Craving** | Type: *"Meetha chahiye"* or *"Gosht wala kuch do"* | Correctly maps to *Gulab Jamun* (Desserts) or *Mutton Karahi* (BBQ) |
| **Typo Tolerance** | Type: *"raice and chiken briyani"* | Seamlessly normalises typos and recommends rice/chicken dishes without error |
| **Conversational Guardrail** | Type: *"Tell me a joke"* or *"What's the weather"* | Displays graceful concierge redirect explaining role + shows top dishes |
| **Real-time Budget Alert** | Set budget to PKR 1,000 and add items > PKR 1,000 | Cart displays clear over-budget notification with alternate suggestions |
| **PayPal Sandbox Checkout** | Complete checkout using Sandbox credentials | PayPal modal launches, captures payment, and transitions to live kitchen tracking |
| **Review & Ratings** | Complete meal rating after order placement | Updates item ratings and recalculates dish positive share percentage |

---

## 📁 Repository Structure

```
AI-based-menu-management-system/
├── backend/                       # FastAPI Backend Application
│   └── app/
│       ├── main.py                # REST API endpoints (Menu, Orders, PayPal, AI)
│       └── services/
│           ├── ai_concierge.py    # RAG Recommendation Engine & Intent Parser
│           └── paypal_service.py  # PayPal REST API SDK integration
├── frontend/
│   └── customer/                  # React 19 Customer Web App
│       ├── src/
│       │   ├── components/        # Header, AIChatbotModal, DishCard, FloatingCart
│       │   ├── context/           # Cart, Table, and Toast state providers
│       │   ├── pages/             # Menu, Detail, Cart, Checkout, PayPal, Tracking
│       │   └── services/          # Typed API and PayPal connectors
│       ├── package.json
│       └── vite.config.ts
├── database/                      # PostgreSQL relational schema and initial seed data
│   ├── connection.py              # Threaded connection pool with fallback logic
│   ├── schema.sql                 # SQL table definitions
│   └── init_db.py                 # Initial database seeder
├── static/                        # High-resolution food photography and branding
├── utils/                         # Budget mathematical manager & QR generators
├── LICENSE                        # Open-Source MIT License
├── requirements.txt               # Backend Python dependencies
└── README.md                      # Comprehensive project documentation
```

---

## 👥 Hackathon Submission Checklist

- [x] **Meaningful PayPal Integration:** End-to-end sandbox table payment with order capture.
- [x] **Meaningful AI Integration:** RAG AI concierge powered by Google Gemini 1.5 Flash.
- [x] **Functional Live Prototype:** Live on Netlify and Render with HTTPS.
- [x] **Open-Source License:** Official MIT License included.
- [x] **Comprehensive Documentation:** Setup instructions and test queries provided for judges.

---

## 📄 License
This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
