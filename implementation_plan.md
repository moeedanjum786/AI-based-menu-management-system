# SmartDine — PayPal Hackathon Implementation Plan

> **Project:** SmartDine (AI-Based Restaurant Table Ordering & Menu Management System)  
> **Challenge:** "Build What's Next with PayPal and AI" Global Online Hackathon  
> **Key Focus Areas:** AI-Powered Food Recommendation Chatbot & End-to-End Multi-Channel Payment (Cash, Card, PayPal)

---

## 1. Hackathon Overview & Requirement Mapping

The PayPal Hackathon requires projects to:
1. **Meaningfully integrate at least one PayPal technology, API, SDK, or developer capability** (using the free PayPal Sandbox environment).
2. **Meaningfully incorporate AI into the core experience or functionality**.
3. **Provide a working, fully functional prototype** accessible via a hosted URL or clear local reproduction instructions.
4. **Be published in an open-source repository** with a visible license file.
5. **Include a public demo video** under 3 minutes demonstrating the working solution.

### Requirement-to-Feature Matrix

| Hackathon Criterion | SmartDine Feature | Technical Implementation |
|---|---|---|
| **PayPal Integration** | Multi-Method Payment with PayPal Sandbox Checkout | Integration of official `@paypal/react-paypal-js` Smart Payment Buttons for digital wallets and card checkout, verified server-side with PayPal Orders v2 REST API. |
| **AI Integration** | AI Dining Concierge ("SmartDine AI") | Natural language meal discovery powered by Google Gemini / LLM + DB-grounded candidate matching, considering real-time dish ratings, dietary restrictions, and budget limits. |
| **Functional Demo** | Live Hosted Deployment | Frontend deployed on **Netlify** (`smartdineweb.netlify.app`), Backend API hosted on **Render** (official hackathon sponsor), and PostgreSQL database hosted on **Supabase**. |
| **Open Source Compliance** | Public GitHub Repository | MIT License added to root, with comprehensive documentation on architecture, API schemas, and sandbox testing credentials. |
| **Demo Video** | 3-Minute Video Showcase | Video demonstrating: QR scan $\rightarrow$ AI Concierge chat $\rightarrow$ dish selection $\rightarrow$ cart & budget validation $\rightarrow$ checkout $\rightarrow$ PayPal payment $\rightarrow$ live kitchen order status. |

---

## 2. System Architecture & End-to-End Flow

```
+-----------------------------------------------------------------------------------+
|                           SmartDine Client (React / Vite)                         |
|                                                                                   |
|  [Table QR Scan] ---> [Menu Browsing] <=======> [AI Dining Concierge (Chatbot)]   |
|                               │                                 │                 |
|                               ▼                                 ▼                 |
|                     [Cart & Budget Engine] <─────────── [Dish Recommendations]    |
|                               │                                                   |
|                               ▼                                                   |
|                     [Checkout & Table Order]                                      |
|                               │                                                   |
|                               ▼                                                   |
|                [Payment Selection & Processing]                                   |
|                ├── Cash (Pay at counter / table)                                  |
|                ├── Card (Server brings card machine)                              |
|                └── PayPal (PayPal Smart Payment Button Modal)                     |
|                               │                                                   |
|                               ▼                                                   |
|                     [Live Order Tracking & Kitchen Progress]                      |
+-----------------------------------------------------------------------------------+
                                        │
                                        ▼ HTTPS
+-----------------------------------------------------------------------------------+
|                        FastAPI Backend Engine (Render)                            |
|                                                                                   |
|  • /api/menu, /api/tables, /api/orders (Existing Core Services)                   |
|  • /api/ai/recommend (AI Intent Extraction & Menu Matching Engine)                |
|  • /api/payments/paypal/create-order (PayPal v2 Orders API client)                |
|  • /api/payments/paypal/capture-order (Server-side Payment Settlement)            |
+-----------------------------------------------------------------------------------+
                                        │
                                        ▼ SQL
+-----------------------------------------------------------------------------------+
|                     Supabase Cloud PostgreSQL Database                            |
|                                                                                   |
|  • menu_items (ratings, tags, spice, prep_time, best_sellers)                     |
|  • orders & order_items (table reference, totals, status)                         |
|  • payments (New: payment_method, amount, paypal_order_id, status)                |
+-----------------------------------------------------------------------------------+
```

---

## 3. Technology Stack & Database Schema Updates

### A. Technologies & Libraries
- **Frontend (`frontend/customer`):**
  - `@paypal/react-paypal-js`: Official PayPal React SDK for rendering localized PayPal smart buttons, debit/credit cards, and modal popups.
  - `lucide-react`: Icons for chatbot, credit card, cash, PayPal, and checkmarks.
- **Backend (`backend/app`):**
  - `requests` / `httpx`: For calling PayPal's OAuth token endpoint (`/v1/oauth2/token`) and Orders endpoint (`/v2/checkout/orders`).
  - Google Gemini API (`google-genai` or light REST): For conversational preference extraction.
- **Environment & Sandbox:**
  - PayPal Developer Sandbox Client ID and Client Secret from [developer.paypal.com](https://developer.paypal.com).

### B. Database Schema Changes (Supabase PostgreSQL)
All updates are non-destructive and backward-compatible with existing tables:

```sql
-- 1. Create payments ledger table
CREATE TABLE IF NOT EXISTS payments (
    payment_id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(order_id) ON DELETE CASCADE,
    payment_method VARCHAR(50) NOT NULL, -- 'paypal', 'cash', 'card'
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    payment_status VARCHAR(50) DEFAULT 'pending', -- 'completed', 'pending', 'failed'
    transaction_reference VARCHAR(255), -- PayPal Order ID or Capture ID
    payer_email VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Add payment columns to orders table
ALTER TABLE orders 
ADD COLUMN IF NOT EXISTS payment_status VARCHAR(50) DEFAULT 'unpaid',
ADD COLUMN IF NOT EXISTS payment_method VARCHAR(50);
```

---

## 4. Feature 1: AI-Powered Food Recommendation Chatbot

### A. Customer User Experience
1. **Accessibility:** An **"AI Concierge"** button will be accessible floating in the bottom-right corner or as a top banner on the Menu home screen.
2. **Interactive Question Wizard (Pill Selectors):**
   - **Dietary:** *[All, Vegetarian, Halal Meat, Gluten-Friendly]*
   - **Spice Level:** *[Mild, Medium, Hot, Any]*
   - **Cuisine Preference:** *[Desi BBQ, Continental, Fast Food, Chinese, Beverages, Sweets]*
   - **Budget Limit:** *[Under PKR 500, Under PKR 1000, Under PKR 1500, No Limit]*
3. **Natural Language Freeform Chat:**
   - Customers can type naturally: *"I want something savory and tender with chicken, under 800 rupees"*.
4. **Actionable Recommendations:**
   - Chatbot responds with a friendly, natural explanation and returns 1–3 dish cards.
   - Each card displays dish photo, rating badge, price, preparation time, and a **"+ Add to Cart"** button that directly adds the dish into the customer's active cart.

### B. Recommendation Logic
1. **Extraction:** Intent and constraints are parsed from the query (category, spice level, max budget, dietary keywords).
2. **Database Query & Grounding:** Candidate dishes are fetched from `menu_items WHERE is_available = TRUE` matching constraints.
3. **Ranking Formula:**
   $$\text{Score} = (\text{avgRating} \times 0.6) + (\text{positiveShare} \times 0.2) + (\text{is\_best\_seller} \times 1.0) + (\text{is\_featured} \times 0.5)$$
4. **Natural Response:** The top 2–3 ranked items are surfaced with an explanation grounded in the dish's culinary characteristics.

---

## 5. Feature 2: Complete Payment Workflow (Cash, Card, PayPal)

### A. Currency Consideration (PKR $\leftrightarrow$ USD)
PayPal Sandbox does not natively support Pakistani Rupee (`PKR`).
- **Solution:** Maintain PKR as the primary restaurant currency throughout the menu and cart. For PayPal payment processing, the system transparently converts the PKR total to USD using a defined rate (e.g., `1 USD = 280 PKR`) and displays both values to the customer (e.g., `PKR 1,400 (~$5.00 USD)`).

### B. Payment Methods Supported
1. **Cash at Table / Counter:**
   - Order marked as `payment_method = 'cash'`, `payment_status = 'pending_cash'`.
   - Informs diner: *"Cash payment selected. Please pay your server or at the reception counter."*
2. **Credit / Debit Card at Table:**
   - Order marked as `payment_method = 'card'`, `payment_status = 'pending_card'`.
   - Informs diner: *"Card payment selected. A server will bring the wireless card terminal to Table X."*
3. **PayPal Digital Payment (Instant Settlement):**
   - Order marked as `payment_method = 'paypal'`, `payment_status = 'paid'` upon capture.
   - Seamlessly handled inside the React SPA via PayPal Smart Payment Buttons.

### C. Step-by-Step PayPal Workflow
```
[Diner clicks "PayPal" on Payment Screen]
                  │
                  ▼
1. Frontend calls: POST /api/payments/paypal/create-order
   Payload: { orderId: 1045 }
                  │
                  ▼
2. Backend queries PayPal API:
   POST https://api-m.sandbox.paypal.com/v2/checkout/orders
   Returns: paypal_order_id (e.g., "5O190127TN364715T")
                  │
                  ▼
3. PayPal smart popup opens in customer's browser.
   Customer signs in with Sandbox Buyer account and clicks "Complete Purchase".
                  │
                  ▼
4. Frontend onApprove callback triggers:
   POST /api/payments/paypal/capture-order
   Payload: { orderId: 1045, paypalOrderId: "5O190127TN364715T" }
                  │
                  ▼
5. Backend calls PayPal Capture API:
   POST https://api-m.sandbox.paypal.com/v2/checkout/orders/{id}/capture
   If successful:
     - Updates orders: payment_status = 'paid'
     - Inserts row in payments table with capture transaction ID
                  │
                  ▼
6. Frontend navigates to Live Order Tracking with a "Verified Paid via PayPal" badge.
```

---

## 6. Technical Challenges, Mitigations & Best Practices

| Challenge | Risk | Solution |
|---|---|---|
| **PayPal Currency Compatibility** | PayPal rejects transactions in `PKR`. | Provide real-time fixed exchange rate conversion to `USD` for the PayPal payload while keeping `PKR` visible on the customer receipt. |
| **AI Latency on Mobile** | Slow LLM responses can degrade user experience. | Use hybrid filtering: fast local/SQL matching first, followed by lightweight LLM prompting (Gemini Flash) with fallback rule-based suggestions. |
| **State Persistence During Payment** | Page reload or redirect losing active table context. | Use `@paypal/react-paypal-js` modal-based execution (does not leave the current SPA URL), keeping `sessionStorage` intact. |
| **Evaluation by Judges** | Judges lack personal PayPal test accounts. | Document pre-configured PayPal Sandbox buyer credentials (username & password) directly in the `README.md` and submission notes. |

---

## 7. Phased Implementation Roadmap

### Phase 1: Database & Backend Services
- **Step 1.1:** Execute SQL migration in Supabase to create `payments` table and add `payment_status` to `orders`.
- **Step 1.2:** Implement PayPal OAuth2 token management and Order Create/Capture routes in FastAPI (`backend/app/main.py`).
- **Step 1.3:** Implement `/api/ai/recommend` endpoint with culinary preference filters and Gemini Flash integration.

### Phase 2: Frontend Payment Integration
- **Step 2.1:** Install `@paypal/react-paypal-js` in `frontend/customer`.
- **Step 2.2:** Create `PaymentScreen.tsx` offering Cash, Card, and PayPal options.
- **Step 2.3:** Integrate the payment screen into the flow right after order submission and display payment verification on the `LiveOrderTrackingScreen`.

### Phase 3: Frontend AI Concierge Chatbot
- **Step 3.1:** Build `AIChatbotModal.tsx` / `AIChatbotDrawer.tsx` component with interactive preference selector pills.
- **Step 3.2:** Build natural language message list and smart recommendation cards with direct `+ Add to Cart` buttons.
- **Step 3.3:** Add floating "Ask AI" trigger button to `MenuHomeScreen.tsx`.

### Phase 4: Verification, Polish & Submission Preparation
- **Step 4.1:** Verify end-to-end flow on desktop browser and mobile device.
- **Step 4.2:** Re-run Vite production build and verify deployment on Netlify and Render.
- **Step 4.3:** Add `LICENSE` (MIT) and update `README.md` with hackathon documentation and PayPal testing credentials.
- **Step 4.4:** Record the <3-minute YouTube demonstration video.

---

## 8. Mandatory vs. Optional Feature Matrix

| Feature | Category | Status in Plan |
|---|---|---|
| **PayPal Sandbox Payment Integration** | **Mandatory** | Core Hackathon Requirement (Orders v2 API + React SDK) |
| **AI Recommendation Capability** | **Mandatory** | Core Hackathon Requirement (SmartDine AI Concierge) |
| **Live Working Web URL** | **Mandatory** | Deployed on Netlify + Render |
| **Public Open-Source Repo & License** | **Mandatory** | GitHub Repository + MIT License |
| **< 3-Minute Demo Video** | **Mandatory** | High-level user journey walkthrough |
| **Cash & Card In-Restaurant Options** | Practical Enhancement | Included to reflect real restaurant dining reality |
| **Split-Bill Calculator** | Optional Improvement | Deferred to post-hackathon |
| **Voice Audio Input for AI** | Optional Improvement | Deferred to post-hackathon |

