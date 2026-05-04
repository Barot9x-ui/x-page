from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import json, os, hashlib, secrets, re, time, jwt
from functools import wraps
from datetime import datetime, timedelta

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)
app.secret_key = secrets.token_hex(32)

# Rate limiting
limiter = Limiter(app=app, key_func=get_remote_address, default_limits=["200 per day", "50 per hour"])

USER_FILE = "users.json"
JWT_SECRET = "your-secret-key-change-in-production"
JWT_EXPIRY_HOURS = 24

# ===== SECURITY UTILITIES =====
def hash_password(pwd: str) -> str:
    salt = secrets.token_bytes(16)
    pwdhash = hashlib.pbkdf2_hmac('sha256', pwd.encode(), salt, 200_000)
    return salt.hex() + pwdhash.hex()

def verify_password(stored: str, provided: str) -> bool:
    try:
        salt = bytes.fromhex(stored[:32])
        stored_hash = bytes.fromhex(stored[32:])
        pwdhash = hashlib.pbkdf2_hmac('sha256', provided.encode(), salt, 200_000)
        return pwdhash == stored_hash
    except:
        return False

def validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password_strength(pwd: str) -> dict:
    """Check password strength and return feedback"""
    feedback = {"score": 0, "message": []}
    
    if len(pwd) < 6:
        feedback["message"].append("Password must be at least 6 characters")
    else:
        feedback["score"] += 1
    
    if len(pwd) >= 12:
        feedback["score"] += 1
    
    if re.search(r'[a-z]', pwd):
        feedback["score"] += 1
    else:
        feedback["message"].append("Add lowercase letters")
    
    if re.search(r'[A-Z]', pwd):
        feedback["score"] += 1
    else:
        feedback["message"].append("Add uppercase letters")
    
    if re.search(r'\d', pwd):
        feedback["score"] += 1
    else:
        feedback["message"].append("Add numbers")
    
    if re.search(r'[!@#$%^&*(),.?":{}|<>]', pwd):
        feedback["score"] += 1
    else:
        feedback["message"].append("Add special characters")
    
    return feedback

def generate_jwt(email: str, name: str) -> str:
    """Generate JWT token"""
    payload = {
        "email": email,
        "name": name,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRY_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def verify_jwt(token: str) -> dict:
    """Verify JWT token"""
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except:
        return None

def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({"message": "Missing token"}), 401
        
        payload = verify_jwt(token)
        if not payload:
            return jsonify({"message": "Invalid or expired token"}), 401
        
        return f(payload, *args, **kwargs)
    return decorated

# ===== FILE OPERATIONS =====
def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return []

def save_users(users):    
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

# ===== PAGE ROUTES =====
@app.route('/')
def home():
    return render_template('register.html')

@app.route("/login.html")
def page_login():
    return render_template("login.html")

@app.route("/services.html")
def services():
    return render_template("services.html")

@app.route("/dashboard.html")
def page_dashboard():
    return render_template("dashboard.html")

# ===== API ROUTES =====

# Registration endpoint with validation
@app.route("/register", methods=['POST'])
@limiter.limit("5 per hour")
def register():
    data = request.get_json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    # Validation
    if not all([name, email, password]):
        return jsonify({"message": "All fields required", "code": "MISSING_FIELDS"}), 400

    if len(name) < 2 or len(name) > 50:
        return jsonify({"message": "Name must be 2-50 characters", "code": "INVALID_NAME"}), 400

    if not validate_email(email):
        return jsonify({"message": "Invalid email format", "code": "INVALID_EMAIL"}), 400

    strength = validate_password_strength(password)
    if strength["score"] < 3:
        return jsonify({
            "message": "Password too weak",
            "code": "WEAK_PASSWORD",
            "feedback": strength["message"]
        }), 400

    users = load_users()
    if any(user['email'] == email for user in users):
        return jsonify({"message": "Email already registered", "code": "EMAIL_EXISTS"}), 409

    users.append({
        "name": name,
        "email": email,
        "password": hash_password(password),
        "created_at": datetime.utcnow().isoformat(),
        "last_login": None
    })

    save_users(users)
    return jsonify({"message": "Registration successful", "code": "SUCCESS"}), 201

# Login endpoint with rate limiting
@app.route('/login', methods=['POST'])
@limiter.limit("10 per hour")
def login():
    data = request.get_json()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({"message": "Email and password required", "code": "MISSING_FIELDS"}), 400

    users = load_users()
    user = None
    
    for u in users:
        if u['email'] == email and verify_password(u['password'], password):
            user = u
            break

    if not user:
        return jsonify({"message": "Invalid email or password", "code": "INVALID_CREDENTIALS"}), 401

    # Generate JWT token
    token = generate_jwt(user['email'], user['name'])
    
    # Update last login
    for u in users:
        if u['email'] == email:
            u['last_login'] = datetime.utcnow().isoformat()
    save_users(users)

    return jsonify({
        "message": f"Welcome back, {user['name']}!",
        "code": "SUCCESS",
        "token": token,
        "user": {
            "name": user['name'],
            "email": user['email'],
            "created_at": user.get('created_at')
        }
    }), 200

# Get all services
@app.route('/api/services', methods=['GET'])
def get_services():
    """Fetch all available services"""
    services = [
        {
            "id": 1,
            "name": "Web Development",
            "description": "Responsive and modern websites tailored to your business needs",
            "icon": "🌐",
            "price": "$500-$5000",
            "features": ["Responsive Design", "SEO Optimization", "Fast Performance"]
        },
        {
            "id": 2,
            "name": "Mobile Apps",
            "description": "Custom mobile applications for Android and iOS to engage your customers",
            "icon": "📱",
            "price": "$1000-$10000",
            "features": ["Native Apps", "Cross-platform", "Push Notifications"]
        },
        {
            "id": 3,
            "name": "Cloud Solutions",
            "description": "Secure and scalable cloud hosting, storage, and deployment services",
            "icon": "☁️",
            "price": "$200-$2000/month",
            "features": ["Auto Scaling", "24/7 Support", "99.9% Uptime"]
        },
        {
            "id": 4,
            "name": "Data Analytics",
            "description": "Advanced analytics and reporting to understand your business metrics",
            "icon": "📊",
            "price": "$300-$3000",
            "features": ["Real-time Dashboards", "Predictive Analytics", "Custom Reports"]
        },
        {
            "id": 5,
            "name": "AI & Machine Learning",
            "description": "Intelligent solutions using cutting-edge AI technology",
            "icon": "🤖",
            "price": "$2000-$20000",
            "features": ["Custom Models", "NLP", "Computer Vision"]
        },
        {
            "id": 6,
            "name": "Security Audits",
            "description": "Comprehensive security assessments and vulnerability testing",
            "icon": "🔒",
            "price": "$1000-$5000",
            "features": ["Penetration Testing", "Code Review", "Compliance Check"]
        }
    ]
    return jsonify({"services": services}), 200

# Get user profile (protected route)
@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Get user profile information"""
    users = load_users()
    user = next((u for u in users if u['email'] == current_user['email']), None)
    
    if not user:
        return jsonify({"message": "User not found"}), 404
    
    return jsonify({
        "email": user['email'],
        "name": user['name'],
        "created_at": user.get('created_at'),
        "last_login": user.get('last_login')
    }), 200

# Password strength check endpoint
@app.route('/api/password-strength', methods=['POST'])
def check_password_strength():
    """Check password strength and return feedback"""
    data = request.get_json()
    password = data.get('password', '')
    
    if not password:
        return jsonify({"message": "Password required"}), 400
    
    strength = validate_password_strength(password)
    return jsonify(strength), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)
