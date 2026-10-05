# 🍽️ Smart Menu System

AI-Powered Smart Menu & Order Management System for Pakistani Restaurant Chains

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