# AI Finance Manager — Final Year Project

A modular Django-based financial management system with double-entry
accounting, inventory, fixed assets, a REST API, and a starter AI
fraud-detection model.

## What's built so far (Phase 1 — fully working)

- **Accounts app**: custom user model with roles (Super Admin, Company
  Owner, Accountant, Employee), register, login, logout, change
  password, forgot password, edit profile.
- **Companies app**: full CRUD, search, multi-company support with a
  company switcher in the dashboard.
- **Accounting app**: Chart of Accounts (CRUD, search, filter by
  type), Journal Entries (debit = credit by design), auto-generated
  General Ledger with running balance, auto-calculated Trial Balance.
- **Inventory app**: items with SKU, quantity, cost/selling price,
  low-stock alert.
- **Dashboard**: cards (companies, revenue, expenses, profit) +
  Chart.js revenue-vs-expenses chart + recent activity feed.
- **Reports app**: Trial Balance export to PDF (ReportLab) and Excel
  (OpenPyXL).
- **API app**: Django REST Framework endpoints for companies,
  accounts, journal entries, inventory, customers, suppliers, plus
  token-based register/login.
- **AI**: a starter fraud-detection model (scikit-learn IsolationForest)
  with a training script and a `score_journal_entry()` helper ready to
  wire into a view.
- **Admin panel**: every model above is registered in Django Admin.

## What's scaffolded (models + admin ready, UI to be added next)

- **Transactions app**: Customers, Suppliers, Sales Invoices, Purchase
  Bills, Payments, Budgets — models and admin are done, so you can
  already manage this data at `/admin/`. Building list/CRUD pages for
  these follows the exact same pattern as the `inventory` or
  `companies` app (see below — this is intentional, so you can learn
  the pattern and build the rest yourself, or ask me to continue).
- **Assets app**: Fixed Assets with straight-line and declining-balance
  depreciation calculated automatically as model properties.
- **Business Stability Index, Bankruptcy Prediction, Cash Flow
  Prediction**: not yet built — these are the next AI modules to add
  once you have real transaction data to train on.

---

## Step-by-Step Setup (Beginner Friendly)

### 1. Install Python
Make sure you have **Python 3.10+** installed. Check with:
```bash
python3 --version
```
If not installed, download from https://www.python.org/downloads/

### 2. Open the project folder
Unzip the file you downloaded, then open a terminal inside
`AI_Finance_Manager/`.

### 3. Create a virtual environment (keeps this project's packages separate)
```bash
python3 -m venv venv
```
Activate it:
- **Windows**: `venv\Scripts\activate`
- **Mac/Linux**: `source venv/bin/activate`

You'll know it worked because your terminal prompt will show `(venv)`.

### 4. Install the required packages
```bash
pip install -r requirements.txt
```

### 5. Create the SQLite database
Django will read your models and build the database tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an admin (superuser) account
```bash
python manage.py createsuperuser
```
Follow the prompts (username, email, password).

### 7. (Optional but recommended) Load demo data
This creates a demo user, a demo company, a chart of accounts, and a
few journal entries so you can see the system working immediately:
```bash
python manage.py seed_demo_data
```
This creates login: **username `demo` / password `demo12345`**

### 8. Run the development server
```bash
python manage.py runserver
```
Open your browser at **http://127.0.0.1:8000/**

- Log in with `demo` / `demo12345` (or register a new account at
  `/accounts/register/`)
- Visit `/admin/` and log in with the superuser you created in Step 6
  to manage every module directly.

### 9. Try the AI fraud-detection model (optional)
```bash
python ai_models/train_fraud_model.py
```
This saves `ai_models/fraud_model.joblib`. You can then call
`score_journal_entry(amount, frequency)` from any Django view (see the
docstring in `ai_models/predict.py` for an example) to get a fraud
risk score for a transaction.

---

## How the project is organized (so you can keep building)

```
AI_Finance_Manager/
├── manage.py
├── requirements.txt
├── financeproject/      <- settings.py, urls.py (the project "hub")
├── accounts/             <- users, roles, login/register/profile
├── companies/             <- multi-company CRUD
├── accounting/             <- chart of accounts, journal, ledger, trial balance
├── inventory/               <- stock items + low stock alerts
├── assets/                   <- fixed assets + depreciation (models only)
├── transactions/               <- customers/suppliers/sales/purchase/payments/budget (models only)
├── reports/                     <- PDF/Excel export views
├── dashboard/                    <- home page with cards + charts
├── api/                            <- Django REST Framework endpoints
├── ai_models/                       <- fraud detection training + prediction
├── templates/                        <- shared base.html (sidebar/navbar/footer)
└── static/                            <- css/js
```

### The pattern every module follows
Each Django app has the same five files — once you understand one
app, you understand them all:
1. `models.py` — defines the database table(s)
2. `forms.py` — defines the HTML form for creating/editing
3. `views.py` — the logic (list, create, update, delete)
4. `urls.py` — maps a URL like `/inventory/add/` to a view
5. `templates/<app>/*.html` — the actual pages, extending `base.html`

To finish the **transactions** module (customers, sales invoices,
etc.), copy the `inventory` app's `views.py`/`urls.py`/templates as a
template and repeat for each model in `transactions/models.py`.

---

## Next Steps / Roadmap
1. Build CRUD UI for Customers, Suppliers, Sales Invoices, Purchase
   Bills, Payments, Budget (transactions app) — same pattern as inventory.
2. Build CRUD UI + depreciation report page for Fixed Assets.
3. Add Profit & Loss, Balance Sheet, and Cash Flow Statement report
   views (same idea as `accounting/views.py: trial_balance`, just
   grouping accounts by type instead).
4. Wire the fraud-detection score into the Journal Entry creation
   view so every new entry gets a risk score.
5. Add Business Stability Index and Bankruptcy Prediction (combine
   liquidity/profitability/cash-flow ratios calculated from your
   accounting data into a scikit-learn model).
6. Replace the synthetic training data in
   `ai_models/train_fraud_model.py` with your real exported journal
   entries once you have enough transactions.

If you'd like, tell me which module to build next and I'll continue
in the same style.
