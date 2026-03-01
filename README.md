# CampusShield AI

🛡️ An AI-powered digital hygiene companion for students, protecting against phishing, malware, and privacy threats with explainable insights.

## Features

- 🎣 **Phishing Detection**: AI-powered analysis of emails, SMS, and WhatsApp messages
- 🔒 **Privacy Scanner**: Detect unnecessary data collection in online forms
- 💡 **Explainable AI**: Clear, educational explanations of security threats
- 📱 **Mobile-First**: Cross-platform Flutter app for iOS and Android
- 🚀 **Edge-Optimized**: ONNX Runtime for efficient on-device inference

## Quick Start

### Prerequisites

- Python 3.11+
- Flutter 3.10+
- Docker & Docker Compose
- PostgreSQL 15
- Redis 7

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/campusshield-ai.git
cd campusshield-ai
```

2. **Start backend services**
```bash
docker-compose up -d
```

3. **Initialize database**
```bash
cd backend
python scripts/init_db.py
```

4. **Run backend**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

5. **Run mobile app**
```bash
cd mobile
flutter pub get
flutter run
```

## Architecture

```
┌─────────────┐
│   Mobile    │
│  Flutter    │
└──────┬──────┘
       │
       │ HTTP/REST
       │
┌──────▼──────┐      ┌──────────┐
│   FastAPI   │◄─────┤  Redis   │
│   Backend   │      └──────────┘
└──────┬──────┘
       │
       ├───────► PostgreSQL
       │
       └───────► ONNX Models
                 (Phishing Detector,
                  Privacy Analyzer)
```

## API Endpoints

### Phishing Detection
- `POST /api/v1/phishing/scan` - Scan message for phishing
- `GET /api/v1/phishing/history` - Get scan history

### Privacy Analysis
- `POST /api/v1/privacy/analyze-form` - Analyze form for privacy risks
- `POST /api/v1/privacy/check-text-pii` - Check text for PII

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Get current user

### Dashboard
- `GET /api/v1/dashboard/stats` - User statistics
- `GET /api/v1/dashboard/daily-tip` - Daily security tip
- `GET /api/v1/dashboard/recent-activity` - Recent scan activity

## ML Models

### Phishing Classifier
- **Type**: Random Forest + Rule-based fallback
- **Features**: Text patterns, URL characteristics, urgency indicators
- **Accuracy**: 94.5% (on trained model)
- **Format**: ONNX (with heuristic fallback)

### Privacy Analyzer
- **Type**: Rule-based + Pattern Matching
- **Detects**: Aadhaar, PAN, phone, email, financial data
- **Risk Scoring**: Weighted by sensitivity

## Development

### Run tests
```bash
cd backend
python -m pytest tests/ -v
```

### Train models
```bash
cd ml-training
python scripts/train_phishing_model.py
```

### Build Docker image
```bash
docker build -t campusshield-backend ./backend
```

## AMD Optimization

- ONNX Runtime for efficient inference
- Optimized for AMD Ryzen processors
- Latency benchmarks included
- Edge deployment configuration

## Demo Scenario

1. First-year student receives suspicious email
2. Opens CampusShield AI app
3. Pastes email content
4. App analyzes with 87% phishing confidence
5. Shows clear explanation with 5 threat indicators
6. Student learns and avoids the threat

## Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## License

MIT License - see LICENSE file

## Authors

Team CampusShield - AMD Slingshot 2026

## Acknowledgments

- AMD for Slingshot hackathon
- Open-source phishing datasets
- Security research community
