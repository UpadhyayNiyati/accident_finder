from datetime import datetime
from random import random
from flask import Flask, Blueprint, jsonify, request
from flask_bcrypt import Bcrypt
from sqlalchemy import func
from models import User, db
from utils.email_utils import send_email  # optional
import random
from datetime import timedelta

auth_bp = Blueprint('auth', __name__, url_prefix="/api/auth")

app = Flask(__name__)
bcrypt = Bcrypt(app)


def generate_otp():
    return str(random.randint(100000, 999999))

# ---------------------------
# REGISTER USER
# ---------------------------
@auth_bp.route("/register", methods=["POST"])
def register_user():
    data = request.json

    user_name = data.get("user_name")
    user_email = data.get("user_email", "").strip().lower()
    user_phone = data.get("user_phone")
    user_password = data.get("user_password")


    # ✅ Required fields
    if not all([user_name, user_email, user_phone, user_password]):
        return jsonify({"message": "All required fields must be provided"}), 400

    # ✅ Duplicate checks
    if User.query.filter(func.lower(User.user_email) == user_email).first():
        return jsonify({"message": "Email already registered"}), 409

    if User.query.filter(User.user_phone == user_phone).first():
        return jsonify({"message": "Phone number already registered"}), 409

   

    try:
        # ✅ Hash password
        hashed_password = bcrypt.generate_password_hash(user_password).decode("utf-8")

        otp = generate_otp()
        otp_expiry = datetime.utcnow() + timedelta(minutes=10)


        # ✅ Create user
        user = User(
            user_name=user_name,
            user_email=user_email,
            user_phone=user_phone,
            user_password=hashed_password,
            otp_code=otp,
            otp_expires_at=otp_expiry,
            email_verified=False
            
        )
        db.session.add(user)
        db.session.commit()

        send_email(
            user_email,
            "Verify your email - OTP",
            f"Your verification OTP is {otp}. It expires in 10 minutes."
        )

        return jsonify({
            "message": "Registration successful.OTP sent to email for verification.",
            "user_id": user.user_id,
            "user_name": user.user_name,
            "user_email": user.user_email,          
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Registration failed", "details": str(e)}), 500
    
@auth_bp.route("/verify-otp-register", methods=["POST"])
def verify_otp():
    data = request.json

    user_email = data.get("user_email", "").strip().lower()
    otp = data.get("otp")

    if not all([user_email, otp]):
        return jsonify({"message": "Email and OTP are required"}), 400

    try:
        user = User.query.filter(func.lower(User.user_email) == user_email).first()

        if not user:
            return jsonify({"message": "User not found"}), 404

        if user.email_verified:
            return jsonify({"message": "Email already verified"}), 400

        if user.otp_code != otp:
            return jsonify({"message": "Invalid OTP"}), 401
        
        if datetime.utcnow() > user.otp_expires_at:
            return jsonify({"message": "OTP expired"}), 401

        user.email_verified = True
        user.otp_code = None
        user.otp_expires_at = None
        db.session.commit()

        return jsonify({"message": "Email verified successfully"}), 200

    except Exception as e:
        return jsonify({"error": "OTP verification failed", "details": str(e)}), 500


# ---------------------------
# LOGIN USER
# ---------------------------
@auth_bp.route("/login", methods=["POST"])
def login_user():
    data = request.json

    user_email = data.get("user_email", "").strip().lower()
    user_password = data.get("user_password")

    if not all([user_email, user_password]):
        return jsonify({"message": "Email and password are required"}), 400

    try:
        user = User.query.filter(func.lower(User.user_email) == user_email).first()

        if not user:
            return jsonify({"message": "Invalid email or password"}), 401

        if not bcrypt.check_password_hash(user.user_password, user_password):
            return jsonify({"message": "Invalid email or password"}), 401

        return jsonify({
            "message": "Login successful",
            "user_id": user.user_id,
            "user_name": user.user_name,
            "user_email": user.user_email
        }), 200

    except Exception as e:
        return jsonify({"error": "Login failed", "details": str(e)}), 500