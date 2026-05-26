from datetime import timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, get_jwt
)
from flask_mail import Message
from extensions import db, mail, BLOCKLIST
from models import User

auth_bp = Blueprint("auth", __name__)


def send_otp_email(user_email, otp_code):
    msg = Message(
        subject="Your OTP Code",
        recipients=[user_email],
        body=f"Your verification code is: {otp_code}\nExpires in 5 minutes."
    )
    try:
        mail.send(msg)
        return True, None
    except Exception as e:
        print(f"[MAIL ERROR] {e}")
        return False, str(e)


@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    if not data or not all([data.get("username"), data.get("email"), data.get("password")]):
        return jsonify({"error": "username, email and password are required"}), 400

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already registered"}), 400

    user = User(username=data["username"], email=data["email"])
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message":       "Account created successfully",
        "access_token":  create_access_token(identity=str(user.id)),
        "refresh_token": create_refresh_token(identity=str(user.id)),
        "user":          user.to_dict()
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data.get("email")).first()

    
    if not user or not user.check_password(data.get("password", "")):
        return jsonify({"error": "Invalid email or password"}), 401

    
    otp = user.generate_otp()
    db.session.commit()

    
    sent, err = send_otp_email(user.email, otp)
    if not sent:
        return jsonify({
            "error": "Login OK but failed to send OTP email.",
            "detail": err,
            
        }), 500

    token = create_access_token(
        identity=str(user.id),
        expires_delta=timedelta(minutes=5)
    )
    return jsonify({"message": "OTP sent to your email", "pre_auth_token": token}), 200


@auth_bp.route("/verify-otp", methods=["POST"])
@jwt_required()
def verify_otp():
    data = request.get_json()
    user = db.session.get(User, int(get_jwt_identity()))

    if not user or not user.is_otp_valid(data.get("otp", "")):
        return jsonify({"error": "Invalid or expired OTP"}), 401

    user.clear_otp()
    db.session.commit()
    return jsonify({
        "access_token":  create_access_token(identity=str(user.id)),
        "refresh_token": create_refresh_token(identity=str(user.id)),
        "user":          user.to_dict()
    }), 200


@auth_bp.route("/resend-otp", methods=["POST"])
@jwt_required()
def resend_otp():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "User not found"}), 404

    otp = user.generate_otp()
    db.session.commit()

    sent, err = send_otp_email(user.email, otp)
    if not sent:
        return jsonify({"error": "Failed to send OTP", "detail": err}), 500
    return jsonify({"message": "New OTP sent"}), 200


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json()
    user = User.query.filter_by(email=data.get("email")).first()

    if user:
        otp = user.generate_otp()
        db.session.commit()
        sent, err = send_otp_email(user.email, otp)
        if not sent:
        
            return jsonify({
                "error": "Could not send reset email.",
                "detail": err,
                "fix": "Check MAIL_USERNAME and MAIL_PASSWORD in your .env file."
            }), 500

    return jsonify({"message": "If that email is registered, a reset code has been sent."}), 200


@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    data = request.get_json()
    email        = data.get("email", "").strip()
    otp          = data.get("otp", "").strip()
    new_password = data.get("new_password", "")

    if not all([email, otp, new_password]):
        return jsonify({"error": "email, otp, and new_password are required"}), 400

    if len(new_password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    user = User.query.filter_by(email=email).first()

    # Always return the same message to avoid leaking whether email exists
    if not user or not user.is_otp_valid(otp):
        return jsonify({"error": "Invalid or expired OTP"}), 401

    user.set_password(new_password)
    user.clear_otp()
    db.session.commit()

    return jsonify({"message": "Password reset successfully. You can now log in."}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": user.to_dict()}), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    BLOCKLIST.add(get_jwt()["jti"])
    return jsonify({"message": "Logged out successfully"}), 200
