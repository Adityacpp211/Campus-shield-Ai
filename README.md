<div align="center">

# Vigil

### An AI-powered digital safety companion.

Understand suspicious messages, spot risky data requests, and make safer decisions online.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-Mobile%20App-02569B?style=flat-square&logo=flutter&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Cache-Redis-DC382D?style=flat-square&logo=redis&logoColor=white)

</div>

---

## Overview

Vigil is an AI-powered digital safety application designed to make everyday online safety easier to understand. It brings phishing message analysis and privacy-risk checks into a mobile experience, with explanations that help users understand *why* something may be unsafe instead of simply displaying a warning.

The project consists of a Flutter mobile client, a Python/FastAPI backend, analysis modules for phishing and privacy risks, and a separate model-training workspace.

## What it does

- **Phishing analysis** — Inspect the text of emails, SMS messages, and chat messages for suspicious language, links, and common phishing indicators.
- **URL risk inspection** — Extract URL characteristics such as IP-based hosts, shortened links, unusual top-level domains, and other structural signals.
- **Privacy form analysis** — Inspect supplied HTML form markup for fields that may request sensitive information, and review signals such as HTTPS and the presence of a privacy policy.
- **Personal information checks** — Detect patterns associated with information such as Aadhaar, PAN, phone numbers, email addresses, dates of birth, addresses, financial details, and passwords.
- **Explainable results** — Present risk levels, indicators, summaries, and recommendations in a more understandable format.
- **Account and scan history** — Register and sign in, keep phishing scan history, and view dashboard statistics, recent activity, and daily security tips.

## How it is built

| Part | Technology | Responsibility |
|---|---|---|
| Mobile application | Flutter, Dart, Provider, Dio | User interface and API communication |
| Backend API | Python, FastAPI, Pydantic | Authentication and application endpoints |
| Persistence | PostgreSQL, SQLAlchemy | User records and scan history |
| Cache/service dependency | Redis | Supporting backend service configured in Docker Compose |
| Phishing analysis | Python, scikit-learn, ONNX Runtime (optional model path) | Feature extraction, risk scoring, and phishing indicators |
| Privacy analysis | Python, regular expressions, BeautifulSoup | Sensitive-field and personal-information pattern checks |
| Model development | pandas, NumPy, scikit-learn, ONNX, skl2onnx | Dataset preparation, training, evaluation, and model export |
| Local services | Docker Compose | Backend, PostgreSQL, and Redis development environment |

## Architecture

```mermaid
flowchart TD
    A[Flutter Mobile App] -->|HTTP / REST| B[FastAPI Backend]
    B --> C[Authentication]
    B --> D[Phishing Analysis]
    B --> E[Privacy Analysis]
    B --> F[Dashboard & History]
    C --> G[(PostgreSQL)]
    D --> G
    F --> G
    B --> H[(Redis)]
    D --> I[ONNX Model when available]
    D --> J[Heuristic fallback]
    K[ML Training Scripts] --> L[Trained model export]
    L -. configured model path .-> I
```

The phishing detector attempts to load an ONNX model from the configured path. If the model is unavailable or inference fails, the implementation falls back to heuristic scoring. The privacy analyzer uses pattern-based checks and HTML parsing.

## Repository layout

```text
.
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # Auth, phishing, privacy, dashboard routes
│   │   ├── core/               # Settings, security, dependencies, logging
│   │   ├── ml/                 # Phishing, privacy, and explanation logic
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # API request and response schemas
│   │   └── services/           # Supporting application services
│   ├── docs/API.md             # API reference
│   ├── scripts/init_db.py     # Database table initialization
│   ├── tests/                  # Backend tests
│   ├── .env.example
│   └── requirements.txt
├── mobile/
│   └── lib/
│       ├── models/             # App data models
│       ├── providers/          # State management
│       ├── screens/            # App screens
│       ├── services/           # Backend API client
│       └── widgets/            # Reusable UI components
├── ml-training/
│   ├── scripts/                # Data collection and model training
│   └── requirements.txt
├── docker-compose.yml
└── README.md
```

## Getting started

### Prerequisites

- Python 3.11 or later
- Flutter SDK (compatible with the Dart SDK constraint in `mobile/pubspec.yaml`)
- Docker and Docker Compose
- Android Studio or another configured Flutter device/emulator

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

### 2. Configure the backend

Copy the example environment file and update the values for your local setup:

```bash
cp backend/.env.example backend/.env
```

Set a strong, unique `SECRET_KEY` before using the application outside local development. Keep real credentials and API keys out of version control.

### 3. Start the backend services

From the repository root:

```bash
docker compose up --build -d
```

This starts the FastAPI backend, PostgreSQL, and Redis services defined in `docker-compose.yml`.

### 4. Initialize the database

After the services are running, create the database tables:

```bash
docker compose exec backend python scripts/init_db.py
```

### 5. Check the API

- API base: `http://localhost:8000`
- Health check: `http://localhost:8000/health`
- Interactive API documentation: `http://localhost:8000/docs`

### 6. Run the Flutter application

In a new terminal:

```bash
cd mobile
flutter pub get
flutter run
```

**Android emulator note:** The mobile API client currently uses `http://localhost:8000/api/v1` as its base URL. For the standard Android emulator, change `localhost` to `10.0.2.2` in `mobile/lib/services/api_service.dart`. For a physical device, use the development machine's reachable LAN IP address and ensure the device can access port `8000`.

## API overview

All application routes are prefixed with `/api/v1`.

| Area | Method | Endpoint | Purpose |
|---|---|---|---|
| Authentication | `POST` | `/auth/register` | Create an account |
| Authentication | `POST` | `/auth/login` | Sign in and receive an access token |
| Authentication | `GET` | `/auth/me` | Get the authenticated user's profile |
| Phishing | `POST` | `/phishing/scan` | Analyze a message for phishing indicators |
| Phishing | `GET` | `/phishing/history` | Retrieve the user's phishing scan history |
| Privacy | `POST` | `/privacy/analyze-form` | Analyze supplied HTML form content |
| Privacy | `POST` | `/privacy/check-text-pii` | Check text for personal-information patterns |
| Dashboard | `GET` | `/dashboard/stats` | Retrieve dashboard statistics |
| Dashboard | `GET` | `/dashboard/daily-tip` | Retrieve a security tip |
| Dashboard | `GET` | `/dashboard/recent-activity` | Retrieve recent scan activity |

Most application endpoints require authentication. See [`backend/docs/API.md`](backend/docs/API.md) for request and response details.

## Model training

The `ml-training` directory contains scripts for collecting/preparing data and training the phishing classifier.

```bash
cd ml-training
pip install -r requirements.txt
python scripts/train_phishing_model.py
```

The training script evaluates a Random Forest classifier and can export an ONNX model when the ONNX conversion dependencies are installed. The backend looks for its model at the path configured by `PHISHING_MODEL_PATH` (default: `./models/phishing_classifier.onnx`). Place the exported model at that location or update the setting accordingly.

The repository also contains a heuristic phishing-scoring fallback, so the API can perform its configured rule-based analysis when an ONNX model is not available. Model performance depends on the dataset and evaluation process; do not assume a particular accuracy without reproducing the evaluation with the intended dataset.

## Running tests

From the backend directory, install the backend dependencies and run:

```bash
cd backend
pip install -r requirements.txt
python -m pytest tests/ -v
```

## Configuration and security notes

- The checked-in Docker Compose configuration contains development database credentials. Replace them before any shared or deployed environment.
- Use a unique secret key and production-grade secrets management outside local development.
- Configure CORS origins for the actual clients that should be allowed to access the API.
- The privacy and phishing modules use pattern-based and heuristic signals in addition to optional model inference. Results are indicators, not proof that a message, URL, or form is safe or malicious.
- Do not submit real passwords, payment details, government identifiers, or other sensitive personal information to a test deployment.
- The current mobile API client has a development base URL configured in source; update it for your target environment.

## Project status

This repository contains the mobile client, backend API, analysis modules, model-training scripts, Docker configuration, and backend tests. Deployment hardening, model availability, platform-specific builds, and end-to-end behavior should be verified in the target environment before describing a release as production-ready.

## Contributing

Contributions, bug reports, and suggestions are welcome. For a change, consider opening an issue first so the scope can be discussed. Keep credentials, generated datasets containing personal information, and local environment files out of commits.

## License

No license file was present in the supplied project archive. Add a `LICENSE` file before declaring the repository open source or specifying reuse permissions.

---

<div align="center">

**Build safer digital habits. One scan at a time.**

</div>
