# BAROT Application Architecture & Data Flow

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Browser (Client)                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         HTML5 + CSS3 + JavaScript                    │   │
│  │  Register | Login | Dashboard | Services             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
              ↓ (HTTP/HTTPS)
┌─────────────────────────────────────────────────────────────┐
│           Flask Web Server (login.py)                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Routes:                                             │   │
│  │  - / → register.html                                │   │
│  │  - /login.html → login.html                         │   │
│  │  - /services.html → services.html                   │   │
│  │  - /dashboard.html → dashboard.html                 │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  API Endpoints:                                      │   │
│  │  POST /register → User registration                 │   │
│  │  POST /login → Authentication & JWT generation      │   │
│  │  GET /api/services → Services list                  │   │
│  │  GET /api/profile → User profile (Protected)        │   │
│  │  POST /api/password-strength → Check password       │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Security Middleware:                                │   │
│  │  - Flask-Limiter → Rate limiting                    │   │
│  │  - JWT Verification → Protected routes              │   │
│  │  - PBKDF2 Hashing → Password security               │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
              ↓ (JSON Data)
┌─────────────────────────────────────────────────────────────┐
│              Data Storage (users.json)                       │
│  [                                                           │
│    {                                                         │
│      "name": "User Name",                                    │
│      "email": "user@example.com",                            │
│      "password": "salt+hash",                                │
│      "created_at": "2026-04-11T10:30:45.123456",             │
│      "last_login": "2026-04-11T15:45:30.987654"              │
│    }                                                         │
│  ]                                                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 User Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│             REGISTRATION FLOW                                │
└─────────────────────────────────────────────────────────────┘

1. User fills registration form
   ↓
2. JavaScript validates input
   - Check email format
   - Check password strength (6+ criteria)
   ↓
3. Submit to POST /register
   ↓
4. Backend validates
   - All fields present ✓
   - Email format valid ✓
   - Password strong enough ✓
   - Email not already registered ✓
   ↓
5. Generate salt + hash password
   - Salt: 16 random bytes
   - Hash: PBKDF2-SHA256 (200,000 iterations)
   ↓
6. Save user to users.json
   - Email
   - Hashed password
   - Created timestamp
   ↓
7. Return success response
   ↓
8. Redirect to login

┌─────────────────────────────────────────────────────────────┐
│             LOGIN FLOW                                       │
└─────────────────────────────────────────────────────────────┘

1. User enters email and password
   ↓
2. JavaScript validates input
   ↓
3. Submit to POST /login
   ↓
4. Backend validates
   - Email and password provided ✓
   ↓
5. Find user by email in users.json
   ↓
6. Verify password
   - Extract salt from stored hash
   - Hash provided password with same salt
   - Compare hashes
   ↓
7. If match:
   - Generate JWT token
   - Payload: email, name, issued time, expiry (24h)
   - Signed with HS256 algorithm
   ↓
8. Update last_login timestamp
   ↓
9. Return:
   - Success message
   - JWT token
   - User info (name, email, created_at)
   ↓
10. JavaScript stores token in localStorage
    ↓
11. Redirect to dashboard

┌─────────────────────────────────────────────────────────────┐
│          PROTECTED ENDPOINT FLOW (Dashboard)                 │
└─────────────────────────────────────────────────────────────┘

1. User accesses /dashboard.html
   ↓
2. JavaScript checks localStorage for token
   ↓
3. If no token:
   - Redirect to login.html
   ↓
4. If token exists:
   - Send GET /api/profile with Bearer token
   ↓
5. Backend middleware:
   - Extract token from Authorization header
   - Verify signature with HS256
   - Check expiry time
   ↓
6. If valid:
   - Return user profile data
   ↓
7. If invalid/expired:
   - Return 401 Unauthorized
   - JavaScript redirects to login
   ↓
8. Display profile info:
   - Email
   - Name (from localStorage)
   - Created date
   - Last login
```

---

## 🔐 Password Security Flow

```
REGISTRATION
─────────────

User enters password: "SecurePass@123"
↓
[Client-side validation]
- Length: ✓ (11 chars >= 6)
- Uppercase: ✓ (S, P)
- Lowercase: ✓ (e, c, u, r, e, a, s, s)
- Number: ✓ (1, 2, 3)
- Special: ✓ (@)
- Score: 5/5 (Strong)
↓
Send to server: "SecurePass@123"
↓
[Server-side validation]
- Check strength again
- Score: 5/5 ✓
↓
Hash password:
1. Generate salt: 16 random bytes (e.g., "a3b2c1d4e5f6...")
2. Apply PBKDF2-SHA256:
   a. Input: "SecurePass@123" + salt
   b. Algorithm: SHA256
   c. Iterations: 200,000
   d. Output: hash (e.g., "f7e8d9c8...")
3. Concatenate: salt + hash
   Result: "a3b2c1d4e5f6...f7e8d9c8..."
↓
Store in users.json: "a3b2c1d4e5f6...f7e8d9c8..."

LOGIN
─────

User enters password: "SecurePass@123"
↓
Retrieve stored hash: "a3b2c1d4e5f6...f7e8d9c8..."
↓
Extract salt: "a3b2c1d4e5f6..."
↓
Hash input password with same salt:
1. Input: "SecurePass@123" + salt "a3b2c1d4e5f6..."
2. PBKDF2-SHA256 (200,000 iterations)
3. Output: "f7e8d9c8..."
↓
Compare:
- Stored hash component: "f7e8d9c8..."
- Computed hash component: "f7e8d9c8..."
- Match? ✓ YES → Login success
- Match? ✗ NO → Login failed
```

---

## 📊 Database Schema

### users.json Structure
```json
[
  {
    "name": "string (2-50 chars)",
    "email": "string (valid email format)",
    "password": "string (64-char salt + 64-char hash = 128 chars)",
    "created_at": "ISO 8601 timestamp",
    "last_login": "ISO 8601 timestamp or null"
  }
]
```

### Example User Record
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "a3b2c1d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2f7e8d9c8b7a6f5e4d3c2b1a0f9e8d7c6b5a4f3e2d1c0b9a8f7e6d5c4b3a2f1e0",
  "created_at": "2026-04-11T10:30:45.123456",
  "last_login": "2026-04-11T15:45:30.987654"
}
```

---

## 🎯 Rate Limiting Rules

```
Global Rate Limit:
- 200 requests per day (per IP)
- 50 requests per hour (per IP)

Specific Endpoints:
- POST /register: 5 requests per hour
- POST /login: 10 requests per hour
- Other endpoints: Follow global limits

Implementation:
- Uses: Flask-Limiter with get_remote_address
- Stores: In-memory (default)
- Header: X-RateLimit-* included in responses
```

---

## 🚀 Service Architecture

### Services API Endpoint
```
GET /api/services

Returns: 6 service objects
- Web Development (icon: 🌐, price: $500-$5000)
- Mobile Apps (icon: 📱, price: $1000-$10000)
- Cloud Solutions (icon: ☁️, price: $200-$2000/month)
- Data Analytics (icon: 📊, price: $300-$3000)
- AI & Machine Learning (icon: 🤖, price: $2000-$20000)
- Security Audits (icon: 🔒, price: $1000-$5000)

Each service includes:
- id: number
- name: string
- description: string
- icon: emoji
- price: string
- features: array of strings
```

### Frontend Service Rendering
```
1. Page load → Fetch /api/services
2. Parse JSON response
3. Render services as cards:
   - Icon + Name + Description
   - Features checklist
   - Price display
   - CTA button

Search Filter:
- Searches: service.name + service.description
- Real-time filtering on input

Category Filter:
- All: Shows all services
- Development: Web Development + Mobile Apps
- Analytics: Data Analytics
- Security: Security Audits
```

---

## 🎨 Frontend State Management

### Local Storage Usage
```javascript
// Authentication
localStorage.setItem('authToken', '<JWT_token>')
localStorage.setItem('userName', '<user_name>')

// Retrieval
const token = localStorage.getItem('authToken')
const userName = localStorage.getItem('userName')

// Cleanup on logout
localStorage.removeItem('authToken')
localStorage.removeItem('userName')
```

### Session Variables
```javascript
// Page state
let selectedServiceFilter = 'all'
let searchQuery = ''
let currentTab = 'profile'

// PDF state
let pdfDoc = null
let pdfTextByPage = []
```

---

## 📡 API Response Examples

### Registration Response (Success - 201)
```json
{
  "message": "Registration successful",
  "code": "SUCCESS"
}
```

### Registration Response (Error - 400)
```json
{
  "message": "Password too weak",
  "code": "WEAK_PASSWORD",
  "feedback": [
    "Add uppercase letters",
    "Add special characters"
  ]
}
```

### Login Response (Success - 200)
```json
{
  "message": "Welcome back, John Doe!",
  "code": "SUCCESS",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "name": "John Doe",
    "email": "john@example.com",
    "created_at": "2026-04-11T10:30:45.123456"
  }
}
```

### Login Response (Error - 401)
```json
{
  "message": "Invalid email or password",
  "code": "INVALID_CREDENTIALS"
}
```

### Profile Response (Success - 200)
```json
{
  "email": "john@example.com",
  "name": "John Doe",
  "created_at": "2026-04-11T10:30:45.123456",
  "last_login": "2026-04-11T15:45:30.987654"
}
```

### Profile Response (Error - 401)
```json
{
  "message": "Invalid or expired token"
}
```

---

## 🔄 Error Handling Flow

```
Error Hierarchy:
├── Input Validation (400 Bad Request)
│   ├── Missing fields
│   ├── Invalid email format
│   ├── Password too weak
│   └── Name invalid length
├── Conflict (409 Conflict)
│   └── Email already registered
├── Authentication (401 Unauthorized)
│   ├── Invalid credentials
│   ├── Token missing
│   ├── Token invalid
│   └── Token expired
└── Server (500 Internal Server Error)
    └── Unexpected errors

Frontend Error Handling:
1. Check response.ok
2. Parse response.json()
3. Show result.message to user
4. Log result.code for debugging
5. Redirect on 401 (to login)
```

---

## 📈 Scalability Considerations

### Current Limitations
- Single-file JSON storage (not suitable for 1000+ users)
- In-memory rate limiting (resets on server restart)
- No backup system

### Recommended Upgrades
- Replace users.json with database (PostgreSQL/MongoDB)
- Use Redis for rate limiting and session storage
- Implement email verification
- Add password reset mechanism
- Implement refresh token rotation
- Add audit logging

---

**Architecture Version**: 2.0  
**Last Updated**: April 11, 2026  
**Status**: Production-Ready (current) → Enterprise-Ready (future)
