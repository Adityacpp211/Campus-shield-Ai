# CampusShield AI - API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

All endpoints (except `/auth/register` and `/auth/login`) require JWT token.

**Header:**
```
Authorization: Bearer <token>
```

## Endpoints

### 1. Authentication

#### Register
```http
POST /auth/register
```

**Request Body:**
```json
{
  "email": "student@university.edu",
  "password": "securepassword123",
  "full_name": "John Doe",
  "institution": "IIT Mumbai",
  "is_first_year": true
}
```

**Response (200):**
```json
{
  "id": 1,
  "email": "student@university.edu",
  "full_name": "John Doe",
  "institution": "IIT Mumbai",
  "is_active": true,
  "is_first_year": true
}
```

#### Login
```http
POST /auth/login
```

**Request Body:**
```json
{
  "email": "student@university.edu",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR...",
  "token_type": "bearer"
}
```

---

### 2. Phishing Detection

#### Scan Message
```http
POST /phishing/scan
```

**Request Body:**
```json
{
  "message_text": "URGENT: Verify your account now!",
  "source_type": "email"
}
```

**Response (200):**
```json
{
  "scan_id": 123,
  "is_phishing": true,
  "risk_score": 85,
  "confidence": 0.92,
  "severity": "HIGH",
  "summary": "This message shows multiple signs of phishing...",
  "detailed_explanation": "...",
  "recommendation": "Do not click any links. Delete immediately.",
  "indicators": [
    "Uses urgent language to create pressure",
    "Contains suspicious URL"
  ],
  "url_analysis": [],
  "timestamp": "2026-03-01T10:30:00Z"
}
```

#### Scan History
```http
GET /phishing/history?limit=50&offset=0
```

**Response (200):**
```json
[
  {
    "scan_id": 123,
    "risk_score": 85,
    "is_threat": true,
    "indicators": ["..."],
    "scanned_at": "2026-03-01T10:30:00Z",
    "scan_type": "phishing"
  }
]
```

---

### 3. Privacy Analysis

#### Analyze Form
```http
POST /privacy/analyze-form
```

**Request Body:**
```json
{
  "html_content": "<form><input name='aadhaar' placeholder='Enter Aadhaar'>...</form>",
  "form_purpose": "registration"
}
```

**Response (200):**
```json
{
  "risk_score": 65,
  "severity": "MEDIUM",
  "total_fields": 10,
  "sensitive_fields": [
    {
      "field_name": "Aadhaar Number",
      "data_type": "aadhaar",
      "risk_level": "high",
      "risk_reason": "Aadhaar is sensitive government ID..."
    }
  ],
  "is_secure": true,
  "has_privacy_policy": false,
  "summary": "⚠️ This form requests 3 sensitive data field(s)...",
  "detailed_explanation": "...",
  "recommendation": "Be cautious. Only share if you trust this organization.",
  "recommendations": ["..."]
}
```

#### Check Text for PII
```http
POST /privacy/check-text-pii?text=My%20Aadhaar%20is%201234%205678%209012
```

**Response (200):**
```json
{
  "pii_detected": true,
  "pii_count": 1,
  "pii_items": [
    {
      "type": "aadhaar",
      "value_preview": "1234 5678 9012",
      "risk_level": "high",
      "position": [15, 29]
    }
  ],
  "warning": "Your message contains sensitive personal information"
}
```

---

### 4. Dashboard

#### Get Stats
```http
GET /dashboard/stats
```

**Response (200):**
```json
{
  "total_scans": 25,
  "threats_detected": 5,
  "safe_messages": 20,
  "average_risk_score": 42.5,
  "recent_scans_count": 8,
  "unread_alerts": 2,
  "protection_score": 75
}
```

#### Daily Tip
```http
GET /dashboard/daily-tip
```

**Response (200):**
```json
{
  "title": "🔒 Use Strong, Unique Passwords",
  "content": "Create passwords with 12+ characters...",
  "action": "Set up a password manager like Bitwarden"
}
```

---

## Error Responses

```json
{
  "detail": "Error message here"
}
```

**Status Codes:**
- 200: Success
- 400: Bad Request
- 401: Unauthorized
- 500: Internal Server Error
