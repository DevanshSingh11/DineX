<div align="center">

# DineX

**A QR-menu ordering platform that connects a restaurant table to its kitchen, service desk and bill queue.**

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/windows/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Uvicorn-009688?style=for-the-badge&logo=fastapi&logoColor=white)](dinex/app.py)
[![SQLAlchemy](https://img.shields.io/badge/ORM-SQLAlchemy%202.1-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)](dinex/models.py)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](dinex/db.py)
[![Frontend](https://img.shields.io/badge/Frontend-Vanilla%20JS%20%2B%20CSS-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](web/static)
[![Gemini](https://img.shields.io/badge/AI-Google%20Gemini%20(optional)-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)](dinex/gemini.py)
[![Tests](https://img.shields.io/badge/Tests-44%20passing-success?style=for-the-badge&logo=pytest&logoColor=white)](TEST_REPORT.md)

**B.Tech major project · Medi-Caps University, Indore · CSE (AI) · Batch 2023 – 2027**

[Quick Start](#windows-quick-start) · [Visual Tour](#visual-tour) · [Order Workflow](#how-one-order-travels-through-dinex) · [Development Team](#development-team--academic-attribution)

</div>

---

## Table of Contents

1. [What is DineX?](#what-is-dinex)
2. [Visual Tour](#visual-tour)
3. [Try One Order (5-minute test)](#try-one-order-5-minute-test)
4. [How one order travels through DineX](#how-one-order-travels-through-dinex)
5. [System Architecture](#system-architecture)
6. [Implemented Workflows](#implemented-workflows)
7. [Permissions: restaurant staff vs platform administration](#permissions-restaurant-staff-vs-platform-administration)
8. [DineX AI Assistant](#dinex-ai-assistant)
9. [Project Structure](#project-structure)
10. [Codebase Map](#codebase-map)
11. [Database Models](#database-models)
12. [Windows Quick Start](#windows-quick-start)
13. [Configuration](#configuration)
14. [Run the Tests](#run-the-tests)
15. [API Notes](#api-notes)
16. [Troubleshooting](#troubleshooting)
17. [Project Documents](#project-documents)
18. [Development Team & Academic Attribution](#development-team--academic-attribution)
19. [License & Copyright](#license--copyright)

---

## What is DineX?

DineX lets a guest scan a QR code on a restaurant table, browse the menu on a phone, customize dishes, place an order and follow its progress live. The kitchen sees the order on a display, floor staff handle service calls and bills, and the owner manages the menu, tables and team. The platform operator approves new restaurants from a separate console.

**Key facts (verified from the code):**

- Each restaurant is a separate tenant with its own staff, menu, tables, orders and reports (`tenant` column on every table in [`dinex/models.py`](dinex/models.py)).
- The running application is the `dinex/` Python package plus the static pages in `web/`. See [Project Structure](#project-structure).
- Prices are stored as integers in the smallest currency unit. The demo restaurant uses INR.
- The guest page and staff workspace refresh every 5 seconds (`setInterval(..., 5000)` in [`web/static/guest.js`](web/static/guest.js) and [`web/static/workspace.js`](web/static/workspace.js)).

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Visual Tour

Real screenshots taken from the running app with the bundled **Saffron Courtyard** demo restaurant. Click a thumbnail to open the full-size image.

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="01-guest-menu.png"><img src="01-guest-menu.png" alt="Guest phone view of the Saffron Courtyard menu for Table 1 with the Ask DineX AI card and search box" width="260" /></a>
      <br /><sub><b>1. Guest menu.</b> A guest scans the Table 1 QR code and lands on the menu, with search, categories and the <i>Ask DineX AI</i> card.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="02-guest-cart.png"><img src="02-guest-cart.png" alt="Guest phone cart showing Moong Dal Chilla and Corn and Lime Chaat with a Place order button" width="260" /></a>
      <br /><sub><b>2. Cart.</b> The guest reviews two dishes, adjusts quantities and taps <i>Place order</i>.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="03-kitchen-queue.png"><img src="03-kitchen-queue.png" alt="Kitchen display with order SC-00002 in Received state and a Mark accepted button" width="420" /></a>
      <br /><sub><b>3. Kitchen display.</b> The new ticket SC-00002 appears as <i>Received</i>. Staff tap <i>Mark accepted</i> to start the preparation stages.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="04-staff-bill.png"><img src="04-staff-bill.png" alt="Staff Bill dialog showing bill 1 for Table 1 with two orders, a total of 340 rupees and an Accept request button" width="420" /></a>
      <br /><sub><b>4. Bill requests.</b> After the guest taps <i>Request bill / checkout</i>, staff open <i>View bill</i> to review the included orders and tap <i>Accept request</i>.</sub>
    </td>
  </tr>
</table>

> The owner dashboard (**Overview**) and **Reports** screens were not captured. The four screens above cover the main guest-to-staff journey.

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Try One Order (5-minute test)

Follow these steps after completing the [Windows Quick Start](#windows-quick-start). You need two browser windows: one for the guest and one for staff.

| # | Window | Open / click | What you should see |
|---|--------|--------------|---------------------|
| 1 | Staff | Open the printed address, e.g. `http://<your-ip>:8000/restaurant`. Sign in with slug `saffron-courtyard`, email `owner@saffroncourtyard.example` and the owner password. | The restaurant workspace with a left menu: *Overview, Orders, Kitchen display, Bill requests, Service requests, Menu & categories, Tables & QR, Team, Reports…* |
| 2 | Staff | **Tables & QR** → **Table 1** → **Show QR** → **Open guest menu**. | The guest page titled "Saffron Courtyard · Table 1" with tabs *Menu, DineX AI, Cart, Orders & bill, Service*. |
| 3 | Guest | Tap **Customize** on a dish, then **Add to cart**. Repeat for a second dish. | A toast "Added to cart." and the tab shows **Cart (2)**. |
| 4 | Guest | Open **Cart (2)** and tap **Place order**. | A toast "Order SC-00001 received." The **Orders & bill** tab shows the order with a **Received** badge. |
| 5 | Staff | Open **Kitchen display**. | A ticket with the same order number, table, dishes and a **Mark accepted** button. (Refreshes every 5 s.) |
| 6 | Staff | Click **Mark accepted**, then **Mark preparing**, then **Mark ready**, then **Mark served**. | The badge changes after each click: Accepted → Preparing → Ready → Served. |
| 7 | Guest | Stay on **Orders & bill**. | Within about 5 seconds the badge and the timeline follow the kitchen (for example *Preparing*, with *Received* and *Accepted* in the history). |
| 8 | Guest | Tap **Request bill / checkout**, then **Confirm bill request**. | A bill appears for the visit. Further orders pause while the bill is open. |
| 9 | Staff | Open **Bill requests** → **View bill** → **Accept request**, then move the bill on (prepare, awaiting payment, paid, completed). | The bill steps through *Pending → Accepted → Prepared → Awaiting payment → Paid → Completed*. Payment confirmation needs the payment permission (the Owner has it). |

<div align="right"><a href="#dinex">Back to top</a></div>

---

## How one order travels through DineX

This is the code path verified for one complete order.

| Step | What happens | Where in the code |
|------|--------------|-------------------|
| 1. Guest scans QR | The QR URL is `/t/<slug>/<table_id>#<signature>`. The page calls `POST /api/guest/enter/{slug}`. The server checks the table is active and verifies an HMAC signature, then creates a `Visit` and returns a 48-hour bearer token. | [`dinex/routes/guest.py`](dinex/routes/guest.py) `enter()`, [`dinex/security.py`](dinex/security.py) `qr_signature()` |
| 2. Guest loads menu | `GET /api/guest/menu` returns the restaurant, table and available dishes with their customization groups. | `guest_menu()`, [`dinex/catalog.py`](dinex/catalog.py) `menu()` |
| 3. Guest places order | `submitOrder()` sends `POST /api/guest/orders` with a `request_key` and cart lines. The key makes retries safe. | [`web/static/guest.js`](web/static/guest.js) `submitOrder()` |
| 4. Backend validates and prices | `place()` rejects closed tables or visits with an open bill, re-prices every line from the database (never trusts the browser), checks option limits, adds tax and service charge, and creates `orders` and `order_lines` rows. Order number looks like `SC-00001`. | [`dinex/ordering.py`](dinex/ordering.py) `place()`, `priced_line()` |
| 5. Status history is written | `change_order(..., "received")` sets the status and appends an `order_history` row. An `audit` row records `order.placed`. | `change_order()` |
| 6. Kitchen queue updates | The kitchen page polls `GET /api/restaurant/kitchen` and lists every order that is not *completed* or *cancelled*. | [`dinex/routes/restaurant.py`](dinex/routes/restaurant.py) `kitchen()`, [`web/static/operations.js`](web/static/operations.js) |
| 7. Staff advance the ticket | `PUT /api/restaurant/orders/{id}/status`. Only one forward step is allowed: `received → accepted → preparing → ready → served`. Cancellation needs the orders permission and a reason. | `order_status()`, `KITCHEN_NEXT` in `ordering.py` |
| 8. Guest sees live status | The guest page polls `GET /api/guest/state` every 5 seconds and redraws the order badge and history timeline. | `state()`, `refreshState()` in `guest.js` |
| 9. Bill and checkout | `POST /api/guest/bills` groups all unbilled orders of the visit into one `bills` row. Staff step the bill with `PUT /api/restaurant/bills/{id}`. On *completed*, the orders become *completed* and the visit closes. | `request_bill()`, `advance_bill()`, `BILL_NEXT` |

### Guest order flowchart

```mermaid
flowchart TD
    A([Guest scans Table QR]) --> B["POST /api/guest/enter<br/>Visit + token created"]
    B --> C[Guest browses menu<br/>and taps Customize]
    C --> D[Add to cart]
    D --> E[Tap Place order]
    E --> F{"Backend checks<br/>table open, no open bill,<br/>dishes available, option rules"}
    F -- rejected --> C
    F -- accepted --> G["Order saved<br/>status: received"]
    G --> H[/"Kitchen display<br/>shows new ticket"/]
    H --> I["Kitchen: accepted"]
    I --> J["Kitchen: preparing"]
    J --> K["Kitchen: ready"]
    K --> L["Served to table<br/>status: served"]
    G -. "guest page refreshes every 5 s" .-> M([Guest sees live status])
    L --> N[Guest taps Request bill / checkout]
    N --> O["Floor staff: Bill requests<br/>pending, accepted, prepared"]
    O --> P["awaiting_payment, paid"]
    P --> Q(["completed<br/>orders completed, visit closed"])
```

<div align="right"><a href="#dinex">Back to top</a></div>

---

## System Architecture

```mermaid
flowchart LR
    subgraph Browser["Browser (web/)"]
        G["Guest page<br/>guest.html + guest.js"]
        W["Staff workspace<br/>workspace.html + workspace.js,<br/>operations.js, management.js"]
        P["Platform console<br/>platform.js"]
    end
    subgraph Server["FastAPI app (dinex/)"]
        GR["routes/guest.py"]
        RR["routes/restaurant.py"]
        PR["routes/platform.py"]
        BL["ordering.py<br/>catalog.py, payments.py, reports.py"]
        AS["assistant.py<br/>menu_search.py, allergens.py"]
    end
    DB[("SQLite<br/>data/universal.sqlite3")]
    AI["Google Gemini API<br/>(optional)"]

    G -- "visit token, cart lines, questions" --> GR
    GR -- "menu, order status, bill" --> G
    W -- "staff cookie, status changes, bill steps" --> RR
    RR -- "orders, tickets, reports" --> W
    P -- "admin cookie, approvals" --> PR
    PR -- "restaurants, plans, audit" --> P
    GR -- "validated order data" --> BL
    RR -- "status and bill actions" --> BL
    BL -- "SQL reads and writes" --> DB
    GR -- "question + public menu" --> AS
    AS -- "menu rows for the restaurant" --> DB
    AS -- "text and category names only (if key set)" --> AI
    AI -- "interpreted query" --> AS
```

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Implemented Workflows

All labels below are taken from the UI code.

| Workflow | How it works in the UI |
|----------|------------------------|
| **Restaurant registration and approval** | A restaurant owner uses **Register a restaurant** (`/register`). When platform approval is on (default), the restaurant is `pending`. The platform administrator signs in at **Platform administration** (`/platform`) and sets it **Active**. Only then can staff sign in. Statuses: `pending`, `active`, `suspended`, `deactivated`, `rejected`. |
| **Table and QR setup** | **Tables & QR** → create a table → **Show QR** → download the PNG or **Open guest menu**. A QR can be regenerated, which invalidates the old one. QR links are signed with `DINEX_SECRET`. |
| **Guest menu** | Search box, category chips, dietary tags and prep time per dish. Dishes marked unavailable are hidden. |
| **Item customization** | **Customize** opens option groups with minimum and maximum picks and optional price add-ons, plus a note. The server re-checks every selection. |
| **Cart** | **Cart (n)** tab: change quantity, **Edit**, **Remove**, then **Place order**. The cart survives a page refresh. A failed network call shows **Retry submission** and reuses the same `request_key`. |
| **Kitchen queue** | **Kitchen display** with a *Preparation stage* filter. Buttons: **Mark accepted**, **Mark preparing**, **Mark ready**, **Mark served**. |
| **Service calls** | Guests use the **Service** tab. Request kinds: `waiter`, `water`, `cutlery`, `assistance`, `issue`, `ingredient_check`. Staff handle them in **Service requests** (`open → accepted → resolved`). |
| **Billing** | Guest: **Request bill / checkout**. Staff: **Bill requests** with **View bill**. Steps: `pending → accepted → prepared → awaiting_payment → paid → completed`. Staff may add a charge or discount during *prepared* (needs the adjust permission and a reason). Payments are recorded manually (cash, UPI or card); no online payment gateway is integrated. |
| **Reports and audit** | **Reports** show paid revenue, order value, categories and table activity. **Audit log** lists actions such as `order.placed` and `bill.paid`. |
| **AI assistant** | **Ask DineX AI** / **DineX AI** tab. See [DineX AI Assistant](#dinex-ai-assistant). |

<details>
<summary><b>Order and bill statuses (exact values from code)</b></summary>

- Order: `received → accepted → preparing → ready → served → completed` (or `cancelled` from `received` / `accepted` only, with a reason). `completed` is set automatically when the bill completes.
- Bill: `pending → accepted → prepared → awaiting_payment → paid → completed` (or `cancelled`, with a reason, before payment).
- Service request: `open → accepted → resolved`.

Source: `KITCHEN_NEXT`, `BILL_NEXT` in [`dinex/ordering.py`](dinex/ordering.py) and `service_step()` in [`dinex/routes/restaurant.py`](dinex/routes/restaurant.py).
</details>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Permissions: restaurant staff vs platform administration

These are two separate worlds with separate logins.

### Restaurant staff (sign in at `/restaurant`)

Roles come from `BASE` and `OPTIONAL` in [`dinex/security.py`](dinex/security.py).

| Role | Always allowed | Optional extra (granted by Owner) |
|------|----------------|-----------------------------------|
| **Owner** | Everything in the restaurant: overview, profile, team, menu, tables, orders, kitchen, service, checkout, payment, bill adjustments, reports, audit | — |
| **Admin** | Same as Owner except editing the restaurant profile | — |
| **Manager** | Overview, orders, kitchen, service, checkout, reports | `payment`, `adjust` |
| **Kitchen** | Kitchen display only | — |
| **Staff** (floor) | Orders, service requests, checkout | `payment` |

A Floor Staff account may mark a *ready* order as *served* from **Orders** even without the kitchen permission.

### Platform administration (sign in at `/platform`)

A separate `platform_users` account created by `python -m dinex bootstrap`. It can review and approve restaurants, suspend or reject them, manage plans and platform accounts, change the registration-approval policy and read the platform audit log (see [`dinex/routes/platform.py`](dinex/routes/platform.py)). Platform administrators do **not** use restaurant staff logins, and restaurant owners cannot open the platform console.

<div align="right"><a href="#dinex">Back to top</a></div>

---

## DineX AI Assistant

The assistant helps guests search the menu in plain language, for example *"Show me vegetarian starters under ₹300"* or *"I'm allergic to peanuts. Show me desserts under ₹175"*.

- Route: `POST /api/guest/assistant` ([`dinex/routes/guest.py`](dinex/routes/guest.py)). Logic: [`dinex/assistant.py`](dinex/assistant.py), [`dinex/menu_search.py`](dinex/menu_search.py), [`dinex/allergens.py`](dinex/allergens.py).
- It receives only the restaurant's **public menu** from the database. Prices, ingredients and allergen matches are computed by DineX from that data, not invented by the model.
- With a Gemini key (`GEMINI_API_KEY`), Gemini helps interpret the question and optional voice notes (`POST /api/guest/assistant/transcribe`). Without a key, local text search still works.
- Dishes with an unreviewed recipe, a declared allergen or a possible trace are excluded from allergy searches. Guests are told to confirm any real allergy with the kitchen (**Ask the kitchen**).
- The assistant is a plan feature (`Plan.assistant`). If it is off for a restaurant, the **DineX AI** tab is hidden.

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Project Structure

| Path | Used by the running app? | Purpose |
|------|--------------------------|---------|
| [`dinex/`](dinex) | **Yes** | FastAPI backend: `app.py`, `models.py`, `ordering.py`, `catalog.py`, `security.py`, `assistant.py`, `gemini.py`, `reports.py`, `payments.py`, `routes/` |
| [`web/`](web) | **Yes** | Static pages (`index.html`, `register.html`, `guest.html`, `workspace.html`) and JS/CSS in `web/static/` |
| [`starter/`](starter) | Demo data only | Sample restaurant database and menu CSV used by `python -m dinex demo` |
| [`tests/`](tests) | Developer check | 44 pytest tests (ordering, checkout, accounts, assistant, integrity, provider) |
| [`checks/`](checks) | Developer check | Optional browser journey check (`ui_journey.py`, `checks/ui/`) |
| `Start-DineX.bat`, `Add-Demo.bat`, `Set-Gemini-Key.bat`, `Find-DineX-IP.ps1` | Windows helpers | Launcher, demo installer, Gemini key setup, LAN IP finder |
| `.env.example`, `requirements.txt` | Setup | Environment template and pinned dependencies |

<details>
<summary><b>Page routes served by the app</b></summary>

`/` landing · `/register` restaurant registration · `/platform` platform console · `/restaurant` and `/kitchen` staff workspace · `/t/{slug}/{table_id}` guest table page · `/health` health check.
</details>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Codebase Map

```text
DineX/
├── .env.example               # Environment template (secret, database, public URL, AI keys)
├── .gitignore                 # Files Git should ignore (.env, .venv, data, caches)
├── README.md                  # Project documentation (this file)
├── LICENSE                    # MIT License text
├── requirements.txt           # Pinned Python dependencies
├── Start-DineX.bat            # One-click Windows launcher
├── Add-Demo.bat               # Adds the Saffron Courtyard demo restaurant
├── Set-Gemini-Key.bat         # Saves the optional Gemini key to .env
├── Find-DineX-IP.ps1          # Finds the LAN IP for phone testing
├── API_DOCUMENTATION.md       # API contract and examples
├── DATABASE_SCHEMA.md         # Tables, tenant keys, migrations
├── IMPLEMENTATION_PLAN.md     # Architecture and phase plan
├── SECURITY_REVIEW.md         # Security review notes
├── TEST_REPORT.md             # Test results and limits
│
├── dinex/                     # FastAPI backend (the running app)
│   ├── __main__.py            # CLI: init, bootstrap, serve, demo, set-gemini
│   ├── app.py                 # App setup, page routes, security headers
│   ├── config.py              # Reads .env settings
│   ├── db.py                  # SQLite engine and migrations
│   ├── models.py              # Database tables (SQLAlchemy)
│   ├── schemas.py             # Request validation models
│   ├── security.py            # Passwords, tokens, QR signatures, roles
│   ├── catalog.py             # Menu reads and writes
│   ├── ordering.py            # Order placing, pricing, status and bill steps
│   ├── payments.py            # Manual payment records
│   ├── reports.py             # Revenue and activity reports
│   ├── assistant.py           # DineX AI assistant logic
│   ├── menu_search.py         # Local menu search used by the assistant
│   ├── allergens.py           # Allergen checks for assistant answers
│   ├── gemini.py              # Optional Google Gemini client
│   ├── demo.py                # Demo restaurant installer
│   └── routes/
│       ├── guest.py           # Guest APIs: enter, menu, orders, bill, assistant
│       ├── restaurant.py      # Staff APIs: kitchen, orders, bills, tables, team
│       ├── platform.py        # Platform administration APIs
│       └── media.py           # Menu image upload and serving
│
├── web/                       # Static frontend (no build step)
│   ├── index.html             # Landing page
│   ├── register.html          # Restaurant registration
│   ├── guest.html             # Guest table page
│   ├── workspace.html         # Staff and platform workspace
│   └── static/
│       ├── app.css            # Shared styles
│       ├── guest.js           # Guest menu, cart, tracking, bill
│       ├── guide.js           # DineX AI assistant panel
│       ├── workspace.js       # Staff shell, login, overview
│       ├── operations.js      # Orders, kitchen, bills, service requests
│       ├── management.js      # Menu, tables and QR, team, settings
│       ├── platform.js        # Platform administration screens
│       ├── register.js        # Registration form
│       ├── ui.js              # Shared UI helpers
│       ├── mark.svg           # DineX mark
│       └── fonts/             # Local web fonts
│
├── starter/                   # Demo data
│   ├── Saffron-Courtyard-Menu.csv
│   └── saffron-courtyard.sqlite3
│
├── tests/                     # 44 pytest tests
│   ├── conftest.py            # Test fixtures
│   ├── test_ordering.py       # Order placing and status rules
│   ├── test_checkout.py       # Bill and payment flow
│   ├── test_accounts.py       # Staff, roles and platform accounts
│   ├── test_guide.py          # AI assistant behaviour
│   ├── test_integrity.py      # Tenant isolation and data rules
│   └── test_provider.py       # AI provider fallback
│
├── checks/                    # Optional browser journey check
│   ├── ui_journey.py
│   └── ui/
```

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Database Models

SQLite, created and migrated automatically (`dinex/db.py`, `dinex/models.py`). Every restaurant-owned row carries a `tenant` key and composite foreign keys keep data inside one restaurant.

| Group | Tables |
|-------|--------|
| Platform | `platform_policy`, `plans`, `restaurants`, `platform_users`, `logins`, `audit` |
| Restaurant team | `staff` |
| Menu | `categories`, `items`, `choice_groups`, `choices`, `media` |
| Dining | `dining_tables`, `visits`, `service_requests` |
| Orders and billing | `orders`, `order_lines`, `order_history`, `bills`, `bill_orders`, `payments` |

### Order ER diagram

```mermaid
erDiagram
    restaurants ||--o{ dining_tables : owns
    restaurants ||--o{ items : owns
    dining_tables ||--o{ visits : "has"
    visits ||--o{ orders : "places"
    visits ||--o| bills : "settled by one current"
    orders ||--|{ order_lines : contains
    orders ||--o{ order_history : "logs status in"
    items ||--o{ order_lines : "priced into"
    bills ||--o{ bill_orders : groups
    orders ||--o{ bill_orders : "included in"
    bills ||--o| payments : "paid by"
    staff ||--o{ payments : records

    orders {
        int id PK
        string number "e.g. SC-00001"
        string status "received to completed"
        string request_key "idempotency key"
        int subtotal
        int tax
        int charges
        int total
    }
    order_lines {
        int id PK
        int order_id FK
        int item_id FK
        int quantity
        int unit_price
        json selections
    }
    bills {
        int id PK
        string status "pending to completed"
        int total
    }
    visits {
        int id PK
        int table_id FK
        bool closed
        int expires
    }
```

Deeper notes: [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md).

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Windows Quick Start

**Prerequisites**

- Windows with the `py` launcher and **64-bit Python 3.14** (`Start-DineX.bat` runs `py -3.14`).
- A browser. Phone and PC on the same Wi-Fi if you want to scan the QR from a phone.
- Optional: Node.js 22+ only for the browser journey check.

**Steps**

1. Extract the project and open the folder.
2. Double-click **`Start-DineX.bat`**. It finds your LAN IP, creates `.venv`, installs `requirements.txt`, runs `python -m dinex init`, asks you to create the first **platform administrator** (name, email, password), installs the demo restaurant if the workspace is empty, opens the browser and starts the server on port **8000**.
3. Keep the window open. Use the address it prints (for example `http://192.168.1.25:8000`).
4. Staff sign-in: open `/restaurant`, slug `saffron-courtyard`, email `owner@saffroncourtyard.example`, and the starter owner password supplied with your download. Change it after first sign-in.
5. Continue with [Try One Order](#try-one-order-5-minute-test).

| URL | Screen |
|-----|--------|
| `http://<your-ip>:8000/` | Landing page |
| `http://<your-ip>:8000/restaurant` | Staff sign in |
| `http://<your-ip>:8000/platform` | Platform administration |
| `http://<your-ip>:8000/register` | Register a restaurant |
| `http://<your-ip>:8000/health` | Health check |

<details>
<summary><b>Manual start (without the .bat file)</b></summary>

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m dinex init
.\.venv\Scripts\python.exe -m dinex bootstrap
.\.venv\Scripts\python.exe -m dinex demo --if-empty
.\.venv\Scripts\python.exe -m dinex serve --host 127.0.0.1 --port 8000
```

`dinex` accepts these actions: `init`, `bootstrap`, `serve`, `demo`, `set-gemini`.
</details>

<details>
<summary><b>Use a real phone</b></summary>

Run `ipconfig`, find the Wi-Fi IPv4 address, set `DINEX_PUBLIC_URL=http://<that-ip>:8000` in `.env`, start with `--host 0.0.0.0 --port 8000`, then regenerate the QR code so it contains that address. Allow Python through Windows Firewall on a private network. `Start-DineX.bat` does this automatically.
</details>

<details>
<summary><b>Connect Gemini (optional)</b></summary>

Double-click **`Set-Gemini-Key.bat`**, paste your key into the hidden prompt, then restart DineX. The key is saved to `.env` as `GEMINI_API_KEY`. The model defaults to `gemini-flash-latest` (`DINEX_GEMINI_MODEL`). Without a key the assistant uses local search.
</details>

<details>
<summary><b>Upgrade or add the demo to an existing workspace</b></summary>

Back up `.env` and the `data` folder, copy them into the new folder, then start. Double-click **`Add-Demo.bat`** to add Saffron Courtyard next to existing restaurants; running it again keeps your edits.
</details>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Configuration

Copy `.env.example` to `.env` (the launcher does this and generates a secret). Never commit `.env`.

| Variable | Meaning | Example (safe placeholder) |
|----------|---------|----------------------------|
| `DINEX_SECRET` | Random signing key for QR links. Changing it invalidates printed QR codes. | *(generated by `dinex init`)* |
| `DINEX_DATABASE` | SQLite file path | `data/universal.sqlite3` |
| `DINEX_PUBLIC_URL` | Origin used in QR links and accepted for browser writes | `http://127.0.0.1:8000` |
| `DINEX_SECURE_COOKIES` | `true` when served over HTTPS | `false` |
| `GEMINI_API_KEY`, `DINEX_GEMINI_MODEL` | Optional Gemini credential and model | *(empty)*, `gemini-flash-latest` |
| `DINEX_AI_URL`, `DINEX_AI_MODEL`, `DINEX_AI_KEY` | Optional chat-completions provider used when no Gemini key is set | *(empty)* |

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Run the Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q dinex tests checks
```

Last verified run for this README: **44 passed**. Details: [TEST_REPORT.md](TEST_REPORT.md).

<details>
<summary><b>Optional browser journey check (Node.js 22+)</b></summary>

```powershell
npm ci --prefix checks/ui
.\.venv\Scripts\python.exe checks/ui_journey.py
```
</details>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## API Notes

<details>
<summary><b>Main routes (verified from <code>dinex/routes/</code>)</b></summary>

**Guest** (`/api/guest`, bearer visit token)

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/enter/{slug}` | Validate table QR, start or resume a visit |
| GET | `/menu` | Menu for the visit's restaurant |
| POST | `/orders` | Place an order (idempotent by `request_key`) |
| GET | `/state` | Orders, bills and service requests of the visit |
| POST | `/bills` | Request the bill |
| POST | `/services` | Call a waiter, ask for water and so on |
| POST | `/assistant`, `/assistant/transcribe` | DineX AI question, voice note |

**Restaurant staff** (`/api/restaurant`, staff cookie)

`/login`, `/overview`, `/profile`, `/menu`, `/categories`, `/items`, `/tables`, `/tables/{id}/qr`, `/staff`, `/orders`, `/kitchen`, `PUT /orders/{id}/status`, `/bills`, `PUT /bills/{id}`, `/services`, `/reports`, `/audit`.

**Platform** (`/api/platform`, platform cookie)

`/login`, `/overview`, `/restaurants`, `PUT /restaurants/{id}/state`, `/plans`, `/accounts`, `/policy`, `/audit`. Public: `POST /api/register`.

Write requests must send the header `X-DineX: 1` from the configured origin. Full contract: [API_DOCUMENTATION.md](API_DOCUMENTATION.md).
</details>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Troubleshooting

<details>
<summary><b>"Use the configured DineX origin and request header"</b></summary>

Open the exact address printed by `Start-DineX.bat` (not `0.0.0.0` or an old IP). If your Wi-Fi address changed, restart the launcher, or set `DINEX_PUBLIC_URL` to the new origin and restart.
</details>

<details>
<summary><b>"Python 3.14 was not found"</b></summary>

Install 64-bit Python 3.14 from python.org, reopen the window and start again.
</details>

<details>
<summary><b>"This table QR is inactive or has changed"</b></summary>

Staff regenerated the table's QR or disabled the table. In **Tables & QR**, generate a current QR and scan the new one.
</details>

<details>
<summary><b>Guest cannot order: "A bill is already open for this visit"</b></summary>

By design, ordering pauses once a bill is requested. Staff can cancel the unpaid bill with a reason, or complete checkout.
</details>

<details>
<summary><b>Phone cannot open the site</b></summary>

Check that phone and PC share the same network and that Windows Firewall allows Python on the private network.
</details>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Project Documents

| File | Contents |
|------|----------|
| [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) | Architecture, permissions, workflows and phases |
| [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) | Entities, tenant keys, migrations and backups |
| [API_DOCUMENTATION.md](API_DOCUMENTATION.md) | API contract and examples |
| [SECURITY_REVIEW.md](SECURITY_REVIEW.md) | Authorization, input handling and threat boundaries |
| [TEST_REPORT.md](TEST_REPORT.md) | Executed tests and limits |
| [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md) | Delivered scope and remaining validation |
| [IMPLEMENTATION_CHANGELOG.md](IMPLEMENTATION_CHANGELOG.md) | Changes by milestone |

<div align="right"><a href="#dinex">Back to top</a></div>

---

## Development Team & Academic Attribution

<table width="100%">
  <tr>
    <td width="33.33%" align="center" valign="middle"><h3>1. Ansh Makwana</h3></td>
    <td width="33.33%" align="center" valign="middle"><h3>2. Devansh Singh Bais</h3></td>
    <td width="33.33%" align="center" valign="middle"><h3>3. Priyanshu Thakur</h3></td>
  </tr>
  <tr>
    <td width="33.33%" align="center" valign="middle"><a href="https://github.com/anshmakwana19"><img src="ansh-makwana.jpg" alt="Photo of Ansh Makwana" width="130" height="130" /></a></td>
    <td width="33.33%" align="center" valign="middle"><a href="https://github.com/DevanshSingh11"><img src="devansh-singh-bais.jpg" alt="Photo of Devansh Singh Bais" width="130" height="130" /></a></td>
    <td width="33.33%" align="center" valign="middle"><a href="https://github.com/Prianshuthakur603"><img src="priyanshu-thakur.jpg" alt="Photo of Priyanshu Thakur" width="130" height="130" /></a></td>
  </tr>
  <tr>
    <td width="33.33%" align="center" valign="middle"><b>AI Integration &amp; Database Developer</b><br />Project Contribution: 33.33%</td>
    <td width="33.33%" align="center" valign="middle"><b>AI &amp; Backend Developer</b><br />Project Contribution: 33.33%</td>
    <td width="33.33%" align="center" valign="middle"><b>Frontend &amp; Guest Experience Developer</b><br />Project Contribution: 33.33%</td>
  </tr>
  <tr>
    <td width="33.33%" align="left" valign="top">🎓 <b>Enrollment:</b> <code>EN23CS304008</code><br />🆔 <b>Scholar No:</b> <code>2302530</code><br />💻 <b>Program:</b> B.Tech – CSE (AI)<br />🏛️ <b>University:</b> Medi-Caps University, Indore<br />📅 <b>Batch:</b> 2023 – 2027</td>
    <td width="33.33%" align="left" valign="top">🎓 <b>Enrollment:</b> <code>EN23CS304015</code><br />🆔 <b>Scholar No:</b> <code>2300747</code><br />💻 <b>Program:</b> B.Tech – CSE (AI)<br />🏛️ <b>University:</b> Medi-Caps University, Indore<br />📅 <b>Batch:</b> 2023 – 2027</td>
    <td width="33.33%" align="left" valign="top">🎓 <b>Enrollment:</b> <code>EN23CS304054</code><br />🆔 <b>Scholar No:</b> <code>2300603</code><br />💻 <b>Program:</b> B.Tech – CSE (AI)<br />🏛️ <b>University:</b> Medi-Caps University, Indore<br />📅 <b>Batch:</b> 2023 – 2027</td>
  </tr>
  <tr>
    <td width="33.33%" align="center" valign="middle"><b>Assigned Core Modules</b></td>
    <td width="33.33%" align="center" valign="middle"><b>Assigned Core Modules</b></td>
    <td width="33.33%" align="center" valign="middle"><b>Assigned Core Modules</b></td>
  </tr>
  <tr>
    <td width="33.33%" align="left" valign="top">• Database models and relations<br />• Menu and order queries<br />• Menu data for the AI assistant</td>
    <td width="33.33%" align="left" valign="top">• Backend API routes<br />• Login and role permissions<br />• Order, kitchen and billing logic<br />• AI assistant backend</td>
    <td width="33.33%" align="left" valign="top">• Guest QR menu, customization and cart<br />• Live order tracking<br />• Bill request and assistant UI<br />• Staff screens</td>
  </tr>
  <tr>
    <td width="33.33%" align="center" valign="middle"><a href="https://github.com/anshmakwana19"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="Ansh Makwana on GitHub" /></a> <a href="https://www.linkedin.com/in/ansh-makwana/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Ansh Makwana on LinkedIn" /></a><br /><a href="mailto:en23cs304008@medicaps.ac.in"><img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email Ansh Makwana" /></a></td>
    <td width="33.33%" align="center" valign="middle"><a href="https://github.com/DevanshSingh11"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="Devansh Singh Bais on GitHub" /></a> <a href="https://www.linkedin.com/in/devansh-singh-bais/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Devansh Singh Bais on LinkedIn" /></a><br /><a href="mailto:en23cs304015@medicaps.ac.in"><img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email Devansh Singh Bais" /></a></td>
    <td width="33.33%" align="center" valign="middle"><a href="https://github.com/Prianshuthakur603"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="Priyanshu Thakur on GitHub" /></a> <a href="https://www.linkedin.com/in/priyanshu-thakur-a39856315/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Priyanshu Thakur on LinkedIn" /></a><br /><a href="mailto:priyanshuthakur3007@gmail.com"><img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email Priyanshu Thakur" /></a></td>
  </tr>
</table>

### Workflow Responsibility Matrix

| Workflow | Ansh | Devansh | Priyanshu |
|----------|------|---------|-----------|
| **Menu and QR setup** | Menu, category, item and table data models and queries | Staff and table API routes, role checks, signed QR credential | Menu management and **Tables & QR** screens |
| **Place an order** | Order, order line and visit tables; relationships and saves | `POST /api/guest/orders` validation, re-pricing, option rules, idempotency | QR entry, menu browsing, **Customize**, **Cart**, **Place order** UI |
| **AI assistant** | Supplies accurate public menu, ingredient and allergen data | `POST /api/guest/assistant` route and Gemini / provider wiring | **DineX AI** tab, **Ask DineX AI** UI, voice and read-aloud controls |
| **Kitchen-to-guest status updates** | `order_history` table and status queries | `PUT /orders/{id}/status`, allowed transitions, permissions | **Kitchen display** screen and live **Orders & bill** tracking |
| **Billing** | `bills`, `bill_orders`, `payments` tables and report queries | Bill transitions, adjustments, payment permission checks | **Request bill / checkout** and **Bill requests** screens |

<sub>Roles follow the assignments agreed by the team. Module paths are from this repository.</sub>

<div align="right"><a href="#dinex">Back to top</a></div>

---

## License & Copyright

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for complete details.

```text
DineX - QR Menu Ordering Platform
Copyright (c) 2026 Ansh Makwana, Devansh Singh Bais, Priyanshu Thakur.
Department of Computer Science & Engineering (AI),
Medi-Caps University, Indore (M.P.), India.
```

<div align="right"><a href="#dinex">Back to top</a></div>

---

<div align="center"><sub>DineX · B.Tech major project · Medi-Caps University, Indore</sub></div>
