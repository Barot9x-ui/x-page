# Quick Start Guide - BAROT Application

## 🚀 Installation

### Step 1: Install Dependencies
```bash
cd c:\Users\ROLAND\OneDrive\Documents\GitHub\BAROT
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python Project/login.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 3: Access the Application
Open your browser and go to:
- **Home**: http://localhost:5000/
- **Login**: http://localhost:5000/login.html
- **Services**: http://localhost:5000/services.html
- **Dashboard**: http://localhost:5000/dashboard.html

---

## 📋 Test Credentials

You can use these to test:

**Register First:**
1. Go to http://localhost:5000/
2. Fill in the registration form
3. Use a strong password (at least 6 chars with uppercase, lowercase, number, and special char)

**Example:**
- Name: John Doe
- Email: john@example.com
- Password: Test@1234

---

## 🎯 Key Features to Test

### 1. **Registration with Password Strength** 
   - Go to home page
   - Try typing a weak password (e.g., "123")
   - See the strength meter update in real-time
   - Requirements checklist shows what's needed
   - Submit with strong password

### 2. **Secure Login**
   - Go to login page
   - Enter your registered email and password
   - See the security badge and smooth animations
   - On success, "Go to Dashboard" button appears

### 3. **Dynamic Services**
   - Click "Services" in navigation
   - See 6+ service cards with animations
   - Use search box to filter services
   - Click filter buttons to categorize

### 4. **Dashboard Profile**
   - After login, view your profile
   - See your email, creation date, last login
   - Switch between Profile, PDF Tools, and Services tabs

### 5. **PDF Tools**
   - Upload a PDF file
   - Select which page to start reading
   - Click "Read PDF" to hear it aloud
   - Click "Stop" to pause

---

## 🔐 Security Features

✅ **Implemented:**
- Password hashing with PBKDF2 (200,000 iterations)
- JWT token authentication (24-hour expiry)
- Rate limiting (5 req/hr on register, 10 req/hr on login)
- Email format validation
- Password strength requirements
- Protected API routes

---

## 📁 Project Structure
```
BAROT/
├── Project/
│   ├── login.py                 # Main Flask app with security
│   └── templates/
│       ├── register.html         # Registration with strength meter
│       ├── login.html            # Secure login page
│       ├── services.html         # Dynamic services with search
│       ├── dashboard.html        # User dashboard
│       └── 3rd.html              # Other template
├── requirements.txt              # Updated with new packages
└── ENHANCEMENTS.md              # Full documentation
```

---

## 🎨 UI/UX Highlights

### Animations
- ✨ Slide-in form animations
- 🎯 Staggered field animations
- 🔄 Smooth transitions
- 📊 Gradient backgrounds
- 🎬 Loading spinners
- 💫 Card pop-in effects

### Design
- 🌈 Beautiful gradient backgrounds
- 🎨 Modern color schemes
- 📱 Mobile-responsive
- ✅ Glassmorphic cards
- 🔘 Smooth button effects

---

## 🛠️ Troubleshooting

### Port Already in Use
If port 5000 is busy:
```bash
# Edit login.py, change last line to:
app.run(debug=True, port=5001)
```

### PDF Not Loading
- Make sure you select a valid PDF file
- Try with a small PDF first (< 10MB)
- Check browser console for errors

### Token Expired
- Login again to get a new token
- Token expires after 24 hours

### Dependencies Not Installing
```bash
# Try updating pip first
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 📚 API Reference

### Register
```
POST /register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "Test@1234"
}
```

### Login
```
POST /login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "Test@1234"
}

Response:
{
  "message": "Welcome back, John Doe!",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

### Get Services
```
GET /api/services

Response:
{
  "services": [
    {
      "id": 1,
      "name": "Web Development",
      "description": "...",
      "icon": "🌐",
      "price": "$500-$5000",
      "features": [...]
    },
    ...
  ]
}
```

### Get Profile (Protected)
```
GET /api/profile
Authorization: Bearer <token>

Response:
{
  "email": "john@example.com",
  "name": "John Doe",
  "created_at": "2026-04-11T10:30:45.123456",
  "last_login": "2026-04-11T15:45:30.987654"
}
```

---

## 💡 Tips & Tricks

1. **Strong Password Example**: `SecurePass@123`
   - ✓ Uppercase: S, P
   - ✓ Lowercase: e, c, u, r, e, a, s, s
   - ✓ Number: 1, 2, 3
   - ✓ Special: @

2. **Remember Me**: Checkbox on login (for future implementation)

3. **Services Search**: Try searching for "cloud", "mobile", "analytics"

4. **Dashboard Tabs**: Switch between Profile, PDF Tools, and Services

5. **Logout**: Click the red "Logout" button in sidebar to clear tokens

---

## 📞 Support

For issues or questions, check:
1. Browser console (F12)
2. Flask server logs
3. ENHANCEMENTS.md for detailed documentation

---

**Version**: 2.0.0  
**Last Updated**: April 11, 2026  
**Status**: ✅ Ready for Testing
