# Smart Crop Recommendation System (`Smart Crop Advisor`)

**Smart Crop Advisor** is a full-stack machine learning web application built to help farmers choose suitable crops based on soil nutrients (`N`, `P`, `K`), soil `pH`, and local weather conditions (`temperature`, `humidity`, `rainfall`). It combines a Scikit-learn **Random Forest Classifier**, a **Python Flask** REST API backend, a **MySQL** relational database for user accounts and prediction history, and a responsive **HTML/CSS/JavaScript** agricultural dashboard featuring **Chart.js** visualizations, **ReportLab PDF** exports, live weather forecasts, **English & Kannada** language support, and an **Admin Analytics** panel.

---

## Table of Contents
1. [Problem Statement & Solution](#problem-statement--solution)
2. [Screenshots Gallery](#screenshots-gallery)
3. [System Architecture & Data Flow](#system-architecture--data-flow)
4. [Key Features](#key-features)
5. [Machine Learning Model & Verified Metrics](#machine-learning-model--verified-metrics)
6. [Input Validation & Supported Crops](#input-validation--supported-crops)
7. [Database Schema (MySQL)](#database-schema-mysql)
8. [Tech Stack](#tech-stack)
9. [Project Folder Structure](#project-folder-structure)
10. [Setup & Installation Guide](#setup--installation-guide)
11. [Running the Application](#running-the-application)
12. [REST API Reference](#rest-api-reference)
13. [Sample Test Inputs](#sample-test-inputs)
14. [Automated Testing](#automated-testing)
15. [Agricultural & ML Disclaimer](#agricultural--ml-disclaimer)

---

## Problem Statement & Solution

Farmers face changing soil fertility, seasonal temperature shifts, and variable rainfall, making crop selection challenging. **Smart Crop Advisor** accepts measurable soil and climate parameters, validates them against realistic agronomic limits, and uses a trained Random Forest Machine Learning pipeline (`99.55%` test accuracy across `22` crops) to output the **top 3 most suitable crops with probability scores**. Each prediction is explicitly labeled as an **ML prediction**, stored in **MySQL** history per user, and paired with separate general agricultural guidance, non-dosage nutrient observations, live weather forecasts, and downloadable PDF reports.

---

## Screenshots Gallery

### 1. Home Page & Illustrative Preview (Desktop)
Shows the hero landing page, illustrative Rice sample preview (`Illustrative values only`), workflow overview, and live Random Forest performance metrics.

![Home Page Desktop](docs/screenshots/01-home-desktop.png)

### 2. Farmer Dashboard — Live ML Prediction & Top 3 Crops
Soil & climate input form (`N`, `P`, `K`, `pH`, `Temperature`, `Humidity`, `Rainfall`) alongside the live **ML Prediction** result card (`Rice — 93.5%`), top 3 probability bars, and the **Download PDF Report** button.

![Dashboard Live ML Prediction](docs/screenshots/02-dashboard-prediction.png)

### 3. Dashboard — Chart.js Visualizations & Non-Dosage Guidance
Interactive **Chart.js** bar chart of entered soil/weather parameters, doughnut chart of the top 3 ML crop probabilities, **Crop Profile & Suitability**, and **General Nutrient & Soil Guidance (Non-Dosage)**.

![Dashboard Charts and Guidance](docs/screenshots/03-dashboard-charts-guidance.png)

### 4. Dashboard — Live Weather Forecast Integration
Displays current temperature, humidity, rainfall, and multi-day forecasts (via OpenWeatherMap when `WEATHER_API_KEY` is configured in `.env`, or Open-Meteo fallback) with a one-click **Use Weather in Form** action.

![Dashboard Weather Forecast](docs/screenshots/04-dashboard-weather.png)

### 5. Bilingual Support — Kannada (`ಕನ್ನಡ`) & English (`EN`)
All UI navigation, form labels, crop names, guidance statuses, and disclaimers translate dynamically using `frontend/translations/en.json` and `frontend/translations/kn.json`.

![Dashboard Kannada Translation](docs/screenshots/05-dashboard-kannada.png)

### 6. Crop Recommendation & Advisory Directory (22 Crops)
Searchable, category-filtered directory covering all 22 supported crops with descriptions, growing seasons, estimated durations, soil suitability, dataset ranges, and a button to load typical values into the Dashboard.

![Crop Advisory Directory](docs/screenshots/06-crop-directory.png)

### 7. Recommendation History (MySQL Persistence)
Displays saved user predictions from MySQL with crop filter, full details modal, PDF report download, and record deletion.

![Recommendation History](docs/screenshots/07-history.png)

### 8. Admin Analytics Dashboard
Role-protected administrator view showing total registered users, total recommendations, Chart.js bar chart of most recommended crops, and recent activity logs across users.

![Admin Analytics Dashboard](docs/screenshots/08-admin-dashboard.png)

### 9. Contact & Farmer Support Page
Validated farmer inquiry form saved to MySQL (`contact_messages`) alongside agricultural support hours and advisory notices.

![Contact and Support](docs/screenshots/09-contact-support.png)

### 10. Mobile Responsive Layout (`390x844`)
Collapsible hamburger navigation drawer, single-column responsive cards, and zero horizontal overflow on mobile devices.

![Mobile Responsive Layout](docs/screenshots/10-mobile-responsive.png)

---

## System Architecture & Data Flow

```text
+-----------------------------------------------------------------------------+
|                        Frontend (HTML / CSS / JS)                           |
|  - Pages: Home, Login/Register, Dashboard, Crop Directory, History,         |
|           Admin, About Us, Contact Us                                       |
|  - Chart.js Visualizations | EN/KN i18n JSON | Client-Side Range Checks     |
+--------------------------------------+--------------------------------------+
                                       | REST JSON + JWT Bearer Token (CORS)
                                       v
+-----------------------------------------------------------------------------+
|                        Backend (Python Flask APIs)                          |
|  - Blueprints: auth, recommend, crops, weather, reports, admin, contact     |
|  - Input Range Validators | Werkzeug Password Hashing | PyJWT Auth          |
|  - ReportLab PDF Generator | OpenWeatherMap / Open-Meteo Weather Client     |
+--------------------+-------------------------------------+------------------+
                     |                                     |
                     v                                     v
+------------------------------------+  +-------------------------------------+
|     ML Engine (Scikit-learn)       |  |         Database (MySQL 8.4)        |
| - Pipeline: SimpleImputer +        |  | - MySQLConnectionPool               |
|   RandomForestClassifier (200 trees)|  | - 100% Parameterized Queries (%s)   |
| - joblib artifacts + predict()     |  | - Tables: users, recommendations,   |
| - Returns Top 3 crops + probs      |  |   contact_messages                  |
+------------------------------------+  +-------------------------------------+
```

**Request Lifecycle (`/api/predict`)**:
1. User enters soil & weather values on `dashboard.html` and submits with a valid JWT token.
2. Flask validates inputs against realistic agricultural bounds (`backend/validators.py`).
3. `ml/predict.py` loads the `joblib` pipeline and `LabelEncoder`, runs `predict_proba()`, and extracts the top 3 crops and probabilities.
4. `database/db.py` persists the parameters, primary crop, confidence, and top 3 JSON into MySQL `recommendations` linked to `users.id`.
5. `backend/crop_knowledge.py` attaches general crop info and non-dosage nutrient observations with the local agriculture officer disclaimer.
6. Frontend renders the result card, nutrient bars, Chart.js charts, advisory cards, and enables PDF report generation.

---

## Key Features

- **ML Crop Recommendation Engine**: Uses a real Scikit-learn `RandomForestClassifier` trained on `Crop_recommendation.csv` (no dummy predictions), returning the top 3 crops with confidence scores.
- **Strict Separation of ML vs Guidance**: Clearly labels model outputs as **ML Prediction** and separates them from **General Agricultural Guidance**, avoiding invented chemical dosages or yield guarantees and advising consultation with a local agriculture officer.
- **Interactive Dashboard & Chart.js**: Live soil nutrient progress bars, input parameter bar chart, top 3 crop probability doughnut chart, and an explicitly badged **Illustrative values only** sample preview (`Rice`, `180 mm`, `26°C`, `pH 6.5`, `N 70%`, `P 55%`, `K 80%`).
- **Downloadable PDF Reports**: Generates structured multi-section A4 PDF summaries via `ReportLab` (`POST /api/reports/pdf` and `GET /api/reports/pdf/<id>`).
- **Live Weather Forecast**: Reads `WEATHER_API_KEY` from `.env` for OpenWeatherMap and automatically falls back to live Open-Meteo forecasts when the key is unset.
- **English & Kannada Language Toggle**: Dedicated translation dictionaries ([en.json](frontend/translations/en.json), [kn.json](frontend/translations/kn.json)) covering `143` UI keys and all `22` crop names, persisted locally and synced to user profiles.
- **Authentication & Role-Based Admin Analytics**: Hashed passwords (`Werkzeug`), JWT bearer tokens (`PyJWT`), per-user recommendation history isolation, and an admin-only analytics dashboard (`/admin.html`).

---

## Machine Learning Model & Verified Metrics

- **Dataset**: Kaggle Crop Recommendation Dataset (`data/Crop_recommendation.csv`) — `2,200` records, `22` balanced classes (`100` samples per crop), `8` columns (`N`, `P`, `K`, `temperature`, `humidity`, `ph`, `rainfall`, `label`).
- **Preprocessing**: Numeric coercion, label normalization, median imputation (`SimpleImputer(strategy="median")`), and stratified 80/20 train/test split (`1,760` train / `440` test rows, `random_state=42`).
- **Classifier**: `RandomForestClassifier(n_estimators=200, random_state=42)` persisted via `joblib`.

| Metric | Verified Score |
| :--- | :---: |
| **Accuracy** | `0.9955` (`99.55%`) |
| **Precision (Weighted)** | `0.9957` (`99.57%`) |
| **Recall (Weighted)** | `0.9955` (`99.55%`) |
| **F1-Score (Weighted)** | `0.9955` (`99.55%`) |
| **Precision / Recall / F1 (Macro)** | `0.9957` / `0.9955` / `0.9955` |

---

## Input Validation & Supported Crops

All API and UI inputs are validated against realistic agricultural ranges:

| Parameter | Unit | Allowed Range |
| :--- | :---: | :---: |
| Nitrogen (`N`) | `kg/ha` | `0` to `200` |
| Phosphorus (`P`) | `kg/ha` | `0` to `200` |
| Potassium (`K`) | `kg/ha` | `0` to `250` |
| Temperature | `°C` | `0` to `55` |
| Relative Humidity | `%` | `5` to `100` |
| Soil pH | `pH` | `3.0` to `10.0` |
| Rainfall | `mm` | `0` to `500` |

**22 Supported Crops**:
`apple`, `banana`, `blackgram`, `chickpea`, `coconut`, `coffee`, `cotton`, `grapes`, `jute`, `kidneybeans`, `lentil`, `maize`, `mango`, `mothbeans`, `mungbean`, `muskmelon`, `orange`, `papaya`, `pigeonpeas`, `pomegranate`, `rice`, `watermelon`.

---

## Database Schema (MySQL)

Defined in [database/schema.sql](database/schema.sql) and accessed exclusively via parameterized queries (`%s`) and `MySQLConnectionPool` in [database/db.py](database/db.py):

- **`users`**: `id`, `full_name`, `email` (unique), `password_hash`, `role` (`'farmer'` | `'admin'`), `location`, `preferred_language`, `created_at`
- **`recommendations`**: `id`, `user_id` (foreign key `fk_recommendations_user` -> `users.id` `ON DELETE CASCADE`), `n`, `p`, `k`, `temperature`, `humidity`, `ph`, `rainfall`, `predicted_crop`, `confidence`, `top_predictions_json`, `created_at`
- **`contact_messages`**: `id`, `name`, `email`, `subject`, `message`, `created_at`

---

## Tech Stack

- **Frontend**: HTML5, CSS3, Vanilla JavaScript, Chart.js 4 (`UMD` CDN)
- **Backend**: Python 3.12, Flask 3.1, Flask-CORS, PyJWT, Werkzeug, python-dotenv, Requests, ReportLab
- **Machine Learning**: Scikit-learn, pandas, numpy, joblib
- **Database**: MySQL 8.4 (`mysql-connector-python` connection pooling)
- **Testing**: `pytest`

---

## Project Folder Structure

```text
smart-crop-advisor/
├── README.md
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
├── docs/
│   └── screenshots/
│       ├── 01-home-desktop.png
│       ├── 02-dashboard-prediction.png
│       ├── 03-dashboard-charts-guidance.png
│       ├── 04-dashboard-weather.png
│       ├── 05-dashboard-kannada.png
│       ├── 06-crop-directory.png
│       ├── 07-history.png
│       ├── 08-admin-dashboard.png
│       ├── 09-contact-support.png
│       └── 10-mobile-responsive.png
├── data/
│   └── Crop_recommendation.csv
├── ml/
│   ├── __init__.py
│   ├── download_dataset.py
│   ├── train_model.py
│   ├── predict.py
│   └── artifacts/
│       ├── crop_model.joblib
│       ├── label_encoder.joblib
│       ├── feature_stats.json
│       └── metrics.json
├── database/
│   ├── __init__.py
│   ├── schema.sql
│   ├── db.py
│   └── init_db.py
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── config.py
│   ├── auth_utils.py
│   ├── validators.py
│   ├── crop_knowledge.py
│   ├── pdf_generator.py
│   └── routes/
│       ├── __init__.py
│       ├── auth.py
│       ├── recommend.py
│       ├── crops.py
│       ├── weather.py
│       ├── reports.py
│       ├── admin.py
│       └── contact.py
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── recommend.html
│   ├── history.html
│   ├── admin.html
│   ├── about.html
│   ├── contact.html
│   ├── css/
│   │   └── styles.css
│   ├── translations/
│   │   ├── en.json
│   │   └── kn.json
│   └── js/
│       ├── config.js
│       ├── i18n.js
│       ├── api.js
│       ├── nav.js
│       ├── auth.js
│       ├── home.js
│       ├── dashboard.js
│       ├── recommend.js
│       ├── history.js
│       ├── admin.js
│       └── contact.js
└── tests/
    ├── __init__.py
    ├── test_ml.py
    ├── test_validation.py
    └── test_api.py
```

---

## Setup & Installation Guide

### 1. Clone the Repository & Create Virtual Environment
```powershell
git clone https://github.com/anupnaik3025/Smart-Corp-Recommendation.git
cd Smart-Corp-Recommendation
python -m venv venv
.\venv\Scripts\pip.exe install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)
Copy `.env.example` to `.env` and update values for your environment:
```powershell
Copy-Item .env.example .env
```

| Variable | Description | Example / Default |
| :--- | :--- | :--- |
| `PORT` | Flask server port | `5000` |
| `SECRET_KEY` / `JWT_SECRET_KEY` | Signing secrets for Flask & JWT | Random strong secret strings |
| `CORS_ORIGINS` | Allowed frontend origins | `http://127.0.0.1:8000,http://localhost:8000` |
| `DB_HOST` / `DB_PORT` | MySQL host and port | `127.0.0.1` / `3306` |
| `DB_USER` / `DB_PASSWORD` | MySQL credentials | `root` / your password |
| `DB_NAME` / `DB_POOL_SIZE` | Database name & pool size | `smart_crop_advisor` / `5` |
| `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` | Optional admin user created by `init_db` | Set securely in `.env` |
| `WEATHER_API_KEY` | Optional OpenWeatherMap API key | Leave blank for Open-Meteo fallback |

### 3. Download Dataset & Retrain Model (Optional — Artifacts Included)
```powershell
.\venv\Scripts\python.exe ml\download_dataset.py
.\venv\Scripts\python.exe ml\train_model.py
```

### 4. Initialize MySQL Database
Start your MySQL server on `DB_HOST:DB_PORT`, then run:
```powershell
.\venv\Scripts\python.exe -m database.init_db
```
Or run [database/schema.sql](database/schema.sql) manually in MySQL CLI:
```sql
SOURCE database/schema.sql;
```

---

## Running the Application

### 1. Start the Flask Backend (`http://127.0.0.1:5000`)
```powershell
.\venv\Scripts\python.exe -m backend.app
```
Health check: `http://127.0.0.1:5000/api/health`

### 2. Start the Frontend Static Server (`http://127.0.0.1:8000`)
In a second terminal:
```powershell
.\venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory frontend
```
Open **`http://127.0.0.1:8000/index.html`** in your browser.

---

## REST API Reference

| Method & Path | Auth | Purpose |
| :--- | :---: | :--- |
| `GET /api/health` | Public | Verify Flask app, ML model load status, and MySQL connectivity |
| `POST /api/auth/register` | Public | Register a farmer account (`role=farmer`, hashed password) |
| `POST /api/auth/login` | Public | Authenticate user and issue JWT bearer token |
| `GET /api/auth/me` | JWT | Fetch authenticated user profile |
| `PATCH /api/auth/language` | JWT | Save preferred language (`en` or `kn`) |
| `POST /api/predict` | JWT | Validate inputs, run ML prediction, save to MySQL, return top 3 crops + guidance |
| `GET /api/history` | JWT | List authenticated user's saved recommendations (`limit`, `offset`) |
| `GET /api/history/<id>` | JWT | Fetch single saved recommendation + guidance (owner or admin) |
| `DELETE /api/history/<id>` | JWT | Delete a saved recommendation owned by the user |
| `GET /api/model-metrics` | Public | Return Random Forest test accuracy, precision, recall, F1, and stats |
| `GET /api/crops` / `GET /api/crops/<crop>` | Public | Return profiles and dataset ranges for all 22 crops |
| `GET /api/weather?city=<name>` | Public | Fetch live weather forecast (OpenWeatherMap via `.env` or Open-Meteo) |
| `POST /api/reports/pdf` | JWT | Generate downloadable ReportLab PDF from posted soil/climate values |
| `GET /api/reports/pdf/<id>` | JWT | Download ReportLab PDF for a saved MySQL recommendation |
| `GET /api/admin/stats` | Admin JWT | Total users, total recommendations, top crops, and recent activity |
| `POST /api/contact` | Public | Validate and store farmer support inquiry in MySQL |

---

## Sample Test Inputs

| Target Crop | N (kg/ha) | P (kg/ha) | K (kg/ha) | Temperature (°C) | Humidity (%) | pH | Rainfall (mm) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Rice** | `90` | `42` | `43` | `20.9` | `82.0` | `6.5` | `202.9` |
| **Maize** | `78` | `48` | `20` | `22.5` | `65.0` | `6.2` | `85.0` |
| **Chickpea** | `40` | `72` | `78` | `18.8` | `16.5` | `7.3` | `80.0` |
| **Cotton** | `120` | `46` | `20` | `24.0` | `80.0` | `6.9` | `80.0` |
| **Coffee** | `105` | `28` | `30` | `25.5` | `58.0` | `6.8` | `160.0` |
| **Watermelon** | `100` | `18` | `50` | `25.5` | `85.0` | `6.5` | `50.0` |

*Note: The Home and Dashboard sample preview card (`Rice`, Rainfall `180 mm`, Temperature `26°C`, pH `6.5`, N `70%`, P `55%`, K `80%`) is explicitly badged **Illustrative values only**.*

---

## Automated Testing

Run the full suite (ML pipeline, input validation, PDF generation, Flask blueprints, and live MySQL CRUD/auth integration):
```powershell
.\venv\Scripts\python.exe -m pytest -v
```
Verified output: `9 passed` across [tests/test_ml.py](tests/test_ml.py), [tests/test_validation.py](tests/test_validation.py), and [tests/test_api.py](tests/test_api.py).

---

## Agricultural & ML Disclaimer

All crop recommendations are **Machine Learning predictions** derived from historical patterns in the Kaggle Crop Recommendation Dataset and **do not guarantee crop yield or farm profit**. General soil and fertilizer observations intentionally contain **no exact chemical dosages**. Always validate soil conditions through a certified soil testing laboratory and consult a **local agriculture officer** or **Krishi Vigyan Kendra (KVK)** before making planting or input decisions.
