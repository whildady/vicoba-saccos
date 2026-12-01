# VICOBA & SACCOS Smart Management & Credit Analytics System 🇹🇿

A production-ready financial management system built for Tanzanian Village Community Banks (VICOBA) and SACCOS, combining **Django backend architecture** with **Python Data Science** (`pandas`, `openpyxl`) for member credit risk scoring and portfolio health tracking.

---

## 🚀 Quick Start Guide

### 1. Activate Virtual Environment
Open PowerShell or Command Prompt in this folder:
```powershell
.\venv\Scripts\Activate.ps1
```
*(Or in Command Prompt: `venv\Scripts\activate.bat`)*

### 2. Run the Development Server
```powershell
python manage.py runserver
```

### 3. Access the System
* **Executive & Analytics Dashboard:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
* **Admin Management Portal:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
  * **Username:** `admin`
  * **Password:** `admin123`

---

## 🏗️ Professional Architecture

```text
vicoba_saccos/
├── config/                 # Project Settings, root URLs, WSGI
├── apps/
│   ├── members/            # Wanachama: KYC, Roles, Status, NIDA
│   ├── savings/            # Hisa (Shares), Akiba, Mfuko wa Jamii
│   ├── loans/              # Mikopo, Wadhamini (Guarantors), Marejesho
│   └── analytics/          # Data Science Scoring & Excel Exporter
├── templates/              # Bootstrap 5 responsive UI & Dashboards
├── static/                 # Static assets (CSS, JS, images)
├── media/                  # Uploads (KYC documents, receipts)
├── .env                    # Environment variables (secret keys, debug mode)
├── requirements.txt        # Locked Python dependencies
└── manage.py
```

---

## 📊 The Data Science Edge

1. **Member Credit Risk Score (0 - 100):**
   * Uses historical repayment performance, share accumulation velocity, active debt-to-savings ratios, and membership longevity.
   * Categorizes members into:
     * `80 - 100`: **Low Risk (Anakopesheka Sana)**
     * `60 - 79`: **Moderate Risk (Anakopesheka)**
     * `40 - 59`: **Fair Risk (Anahitaji Wadhamini Zaidi)**
     * `< 40`: **High Risk (Hatari Kukopesha)**
2. **Portfolio at Risk (PAR %):**
   * Computes ratio of overdue/defaulted loans against the total group portfolio in real time.
3. **One-Click Excel Ledger Export:**
   * Generates formatted Excel reports for Annual General Meetings (Mkutano Mkuu wa Mwaka).

---

## 💼 Monetization Roadmap in Tanzania
1. **Pilot with 1-2 Local Groups:** Offer free deployment to a local VICOBA group (church, neighborhood, university) to gather real feedback.
2. **Monthly Subscription (SaaS):** Charge TZS 30,000 - 50,000 / month per group.
3. **Setup & Training Fee:** Charge TZS 200,000 - 500,000 for training the Treasurer and Secretary and importing existing paper books.
