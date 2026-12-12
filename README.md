# smart Crop Advisor (`Smart Crop Recommendation System`)

> **Helping farmers and agricultural learners choose suitable crops using soil nutrients, weather data, and Machine Learning.**

**Smart Crop Advisor** is a beginner-friendly, full-stack web application that analyzes your soil values (**Nitrogen**, **Phosphorus**, **Potassium**, **pH**) and local climate (**Temperature**, **Humidity**, **Rainfall**) to recommend the **Top 3 most suitable crops** with confidence scores. It also provides crop growing guides, non-dosage soil tips, live weather forecasts, downloadable PDF reports, a personal MySQL history log, an Admin Analytics page, and full **English / Kannada (`ಕನ್ನಡ`)** language support.

---

## At a Glance

| Feature | Summary |
| :--- | :--- |
|      |
| **Main Goal** | Recommend the best-fitting crops for given soil and weather conditions |
| **Machine Learning Model** | Random Forest Classifier (`99.55%` test accuracy across `22` crops) |
| **Supported Languages** | English (`EN`) and Kannada (`ಕನ್ನಡ`) |
| **Frontend** | HTML5, CSS3, JavaScript, Chart.js (responsive on mobile, tablet, and desktop) |
| **Backend & Database** | Python Flask REST APIs + MySQL 8.4 + ReportLab PDF reports |
| **Live Weather** | OpenWeatherMap (via `.env` key) with automatic free Open-Meteo fallback |

---

## How It Works (In 4 Simple Steps)

1. **Enter Soil & Climate Details**: Type your soil nutrients (`N`, `P`, `K`), `pH`, `Temperature`, `Humidity`, and `Rainfall` (or load the illustrative sample).
2. **ML Analysis**: The Flask API validates your numbers and sends them to a trained Scikit-learn **Random Forest** model (`2,200` historical crop records).
3. **View Recommendations & Guidance**: See your **Top 3 ML Predicted Crops**, visual Chart.js graphs, live weather forecast, general crop information, and general soil care tips.
4. **Save & Download Reports**: Every check is saved in your **MySQL History**, and you can download a formatted **PDF Report** with one click.

---

## Project Pictures (Visual Walkthrough)

### Home Page & Sample Preview
A clean welcome page explaining how the system works, along with an **Illustrative Sample** preview card (`Rice`, `180 mm` rainfall, `26°C`, `pH 6.5`) and live ML accuracy metrices.

![Home Page Desktop](docs/screenshots/01-home-desktop.png)

### Farmer Dashboard — Soil Form & Live ML Prediction
Farmers enter their measurements on the left and immediately see the **ML Prediction** (`Rice — 93.5%` confidence), the **Top 3 Predicted Crops**, and a **Download PDF Report** button on the right.

![Dashboard Live ML Prediction](docs/screenshots/02-dashboard-prediction.png)

### Interactive Charts, Crop Profile & Soil Guidance
Visual **Chart.js** graphs help compare soil inputs and prediction probabilities, while separate cards show the crop's growing season, duration, soil suitability, and general non-dosage nutrient observations.

| Charts & Nutrient Guidance | Live Weather Forecast |
| :---: | :---: |
| ![Dashboard Charts and Guidance](docs/screenshots/03-dashboard-charts-guidance.png) | ![Dashboard Weather Forecast](docs/screenshots/04-dashboard-weather.png) |

### Bilingual Interface (Kannada `ಕನ್ನಡ` & English) & 22-Crop Directory
Users can switch the entire interface between **English** and **Kannada** at any time, or browse growing details for all `22` supported crops and load typical values directly into the Dashboard.

| Kannada (`ಕನ್ನಡ`) Language View | 22-Crop Advisory Directory |
| :---: | :---: |
| ![Dashboard Kannada Translation](docs/screenshots/05-dashboard-kannada.png) | ![Crop Advisory Directory](docs/screenshots/06-crop-directory.png) |

### History, Admin Analytics, Support & Mobile View
Logged-in farmers can review or delete past recommendations and re-download PDFs; administrators can monitor overall platform statistics; and the entire interface adapts cleanly to mobile screens.

| MySQL Recommendation History | Admin Analytics Dashboard |
| :---: | :---: |
| ![Recommendation History](docs/screenshots/07-history.png) | ![Admin Analytics Dashboard](docs/screenshots/08-admin-dashboard.png) |

| Contact & Farmer Support | Mobile Responsive View (`390x844`) |
| :---: | :---: |
| ![Contact and Support](docs/screenshots/09-contact-support.png) | ![Mobile Responsive Layout](docs/screenshots/10-mobile-responsive.png) |

---

## Understanding the Inputs

Not sure what each field means? Here is a simple guide to the 7 inputs and their allowed ranges:

| Input Field | Plain Meaning | Unit | Allowed Range |
| :--- | :--- | :---: | :---: |
| **Nitrogen (`N`)** | Supports healthy green leaf and stem growth | `kg/ha` | `0` to `200` |
| **Phosphorus (`P`)** | Helps strong root development and flowering | `kg/ha` | `0` to `200` |
| **Potassium (`K`)** | Improves water balance, fruit/grain quality, and stress tolerance | `kg/ha` | `0` to `250` |
| **Soil pH** | Measures how acidic (`< 7`) or alkaline (`> 7`) the soil is | `pH` | `3.0` to `10.0` |
| **Temperature** | Average air temperature in your growing area | `°C` | `0` to `55` |
| **Humidity** | Moisture level in the air | `%` | `5` to `100` |
| **Rainfall** | Seasonal rainfall received in the region | `mm` | `0` to `500` |

### Supported Crops (22 Classes)
`Apple`, `Banana`, `Black Gram`, `Chickpea`, `Coconut`, `Coffee`, `Cotton`, `Grapes`, `Jute`, `Kidney Beans`, `Lentil`, `Maize`, `Mango`, `Moth Beans`, `Mung Bean`, `Muskmelon`, `Orange`, `Papaya`, `Pigeon Peas`, `Pomegranate`, `Rice`, and `Watermelon`.

---

## Quick Start Guide (Step-by-Step)

### Prerequisites
- **Python 3.10+** (tested with Python `3.12`)
- **MySQL 8.x** running locally (or any accessible MySQL server)

### Step 1: Download the Project & Install Packages
```powershell
git clone https://github.com/anupnaik3025/Smart-Corp-Recommendation.git
cd Smart-Corp-Recommendation
python -m venv venv
.\venv\Scripts\pip.exe install -r requirements.txt
```

### Step 2: Set Up Your `.env` File
Copy the example settings file to `.env` and enter your MySQL password and secret keys:
```powershell
Copy-Item .env.example .env
```

Key settings inside `.env`:
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`: Your MySQL connection details (default database: `smart_crop_advisor`).
- `SECRET_KEY` and `JWT_SECRET_KEY`: Random secret strings used to sign login tokens.
- `WEATHER_API_KEY` *(optional)*: Add a free OpenWeatherMap API key, or leave it blank to automatically use Open-Meteo's free live weather service.
- `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` *(optional)*: Creates an administrator account when initializing the database.

### Step 3: Set Up the MySQL Database
Make sure your MySQL server is running, then run:
```powershell
.\venv\Scripts\python.exe -m database.init_db
```
This creates the `smart_crop_advisor` database along with three tables:
- `users` (farmer & admin accounts with hashed passwords)
- `recommendations` (soil inputs, predicted crop, confidence, timestamp, linked to `users.id`)
- `contact_messages` (submitted support inquiries)

### Step 4: (Optional) Retrain the ML Model
Pre-trained `.joblib` model files are already included in `ml/artifacts/`. If you want to download the dataset and retrain from scratch:
```powershell
.\venv\Scripts\python.exe ml\download_dataset.py
.\venv\Scripts\python.exe ml\train_model.py
```

### Step 5: Run the App
Open **two terminals** inside the project folder:

**Terminal 1 — Start the Backend API (`http://127.0.0.1:5000`):**
```powershell
.\venv\Scripts\python.exe -m backend.app
```

**Terminal 2 — Start the Frontend (`http://127.0.0.1:8000`):**
```powershell
.\venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory frontend
```

Now open **`http://127.0.0.1:8000/index.html`** in your web browser!

---

## Sample Values You Can Test

Try entering these realistic soil & climate numbers on the **Dashboard** to see the ML model in action:

| Crop to Test | N | P | K | Temperature (°C) | Humidity (%) | pH | Rainfall (mm) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Rice** | `90` | `42` | `43` | `20.9` | `82.0` | `6.5` | `202.9` |
| **Maize** | `78` | `48` | `20` | `22.5` | `65.0` | `6.2` | `85.0` |
| **Chickpea** | `40` | `72` | `78` | `18.8` | `16.5` | `7.3` | `80.0` |
| **Cotton** | `120` | `46` | `20` | `24.0` | `80.0` | `6.9` | `80.0` |
| **Coffee** | `105` | `28` | `30` | `25.5` | `58.0` | `6.8` | `160.0` |
| **Watermelon** | `100` | `18` | `50` | `25.5` | `85.0` | `6.5` | `50.0` |

---

## Project Structure & Technical Details

<details>
<summary><strong>Click to expand Folder Structure</strong></summary>

```text
smart-crop-advisor/
├── README.md                    Project guide & visual walkthrough
├── requirements.txt             Python dependencies
├── pytest.ini                   Pytest configuration
├── .env.example                 Environment variable template
├── docs/screenshots/            Verified UI screenshots
├── data/
│   └── Crop_recommendation.csv  Kaggle Crop Recommendation Dataset (2,200 rows)
├── ml/
│   ├── download_dataset.py      Dataset downloader
│   ├── train_model.py           Preprocessing, missing-value imputation & Random Forest training
│   ├── predict.py               Top-3 prediction helper using saved joblib artifacts
│   └── artifacts/               Saved crop_model.joblib, label_encoder.joblib, metrics.json
├── database/
│   ├── schema.sql               MySQL tables & foreign keys
│   ├── db.py                    MySQL connection pool & parameterized SQL queries
│   └── init_db.py               Database & optional admin initializer
├── backend/
│   ├── app.py                   Flask application factory, CORS & error handlers
│   ├── config.py                Environment variable loader
│   ├── auth_utils.py            Password hashing & JWT authentication decorators
│   ├── validators.py            Input range & format validation
│   ├── crop_knowledge.py        22-crop advisory info & non-dosage nutrient observations
│   ├── pdf_generator.py         ReportLab PDF export builder
│   └── routes/                  Blueprints (auth, recommend, crops, weather, reports, admin, contact)
├── frontend/
│   ├── *.html                   Home, Login/Register, Dashboard, Crop Directory, History, Admin, About, Contact
│   ├── css/styles.css           Responsive green/white/earthy stylesheet
│   ├── translations/            en.json & kn.json (143 UI keys + 22 crop names)
│   └── js/                      Modular frontend scripts (api, auth, i18n, nav, charts, page logic)
└── tests/
    ├── test_ml.py               ML dataset, training imputation & predict() tests
    ├── test_validation.py       Input validation, crop knowledge, PDF & blueprint tests
    └── test_api.py              End-to-end Flask + MySQL CRUD, auth & admin tests
```

</details>

<details>
<summary><strong>Click to expand ML Model Metrics & Architecture</strong></summary>

- **Training Split**: Stratified 80% train (`1,760` rows) / 20% test (`440` rows)
- **Pipeline**: `SimpleImputer(strategy="median")` -> `RandomForestClassifier(n_estimators=200, random_state=42)`
- **Test Accuracy**: `0.9955` (`99.55%`)
- **Weighted Precision / Recall / F1-Score**: `0.9957` / `0.9955` / `0.9955`
- **Macro Precision / Recall / F1-Score**: `0.9957` / `0.9955` / `0.9955`

**Data Flow**:
`Browser UI (HTML/JS)` -> `Flask REST API (/api/predict)` -> `Input Validator` -> `Random Forest ML Model (predict_proba Top 3)` -> `MySQL History Save` -> `JSON Response (Prediction + Crop Profile + Non-Dosage Guidance)` -> `Dashboard Charts & PDF Report`

</details>

<details>
<summary><strong>Click to expand REST API Endpoints</strong></summary>

| Endpoint | Method | Access | Description |
| :--- | :---: | :---: | :--- |
| `/api/health` | `GET` | Public | Checks Flask, ML artifacts, and MySQL connection |
| `/api/auth/register` | `POST` | Public | Creates a new farmer account (`role=farmer`) |
| `/api/auth/login` | `POST` | Public | Logs in and returns a JWT token |
| `/api/auth/me` | `GET` | JWT | Returns current logged-in user info |
| `/api/auth/language` | `PATCH` | JWT | Saves preferred UI language (`en` or `kn`) |
| `/api/predict` | `POST` | JWT | Runs ML prediction, saves to MySQL, returns top 3 crops + advice |
| `/api/history` | `GET` | JWT | Lists the logged-in user's saved predictions |
| `/api/history/<id>` | `GET` / `DELETE` | JWT | Views details or deletes a user-owned prediction |
| `/api/model-metrics` | `GET` | Public | Returns Random Forest evaluation metrics |
| `/api/crops` & `/api/crops/<name>` | `GET` | Public | Returns crop profiles and dataset ranges |
| `/api/weather?city=<name>` | `GET` | Public | Live forecast via OpenWeatherMap (`.env`) or Open-Meteo |
| `/api/reports/pdf` & `/api/reports/pdf/<id>` | `POST` / `GET` | JWT | Generates downloadable PDF recommendation report |
| `/api/admin/stats` | `GET` | Admin JWT | User count, total predictions, top crops, recent activity |
| `/api/contact` | `POST` | Public | Saves farmer support inquiries to MySQL |

</details>

---

## Running Automated Tests

To verify the ML model, input validators, PDF generation, Flask APIs, and MySQL operations:
```powershell
.\venv\Scripts\python.exe -m pytest -v
```
All `9` tests across [tests/test_ml.py](tests/test_ml.py), [tests/test_validation.py](tests/test_validation.py), and [tests/test_api.py](tests/test_api.py) pass.

---

## Important Agricultural Disclaimer

> All crop recommendations in this application are **Machine Learning predictions** based on historical dataset patterns and **do not guarantee crop yield or farm income**. General soil and fertilizer tips do **not** provide fixed chemical dosages. Always confirm soil nutrient levels at a certified soil testing laboratory and consult your **local agriculture officer** or **Krishi Vigyan Kendra (KVK)** before planting or applying fertilizers.
