import os

from flask import Blueprint, jsonify, redirect, request, session
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from google_auth_oauthlib.flow import Flow

auth_bp = Blueprint("auth", __name__)

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/gmail.readonly",
]

REDIRECT_URI = os.environ.get("GOOGLE_REDIRECT_URI", "http://localhost:5050/auth/callback")


def make_flow():
    client_config = {
        "web": {
            "client_id": os.environ["GOOGLE_CLIENT_ID"],
            "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [REDIRECT_URI],
        }
    }
    return Flow.from_client_config(client_config, scopes=SCOPES, redirect_uri=REDIRECT_URI)


@auth_bp.get("/auth/login")
def login():
    flow = make_flow()
    auth_url, state = flow.authorization_url(
        access_type="offline", include_granted_scopes="true", prompt="consent"
    )
    session["oauth_state"] = state
    session["code_verifier"] = flow.code_verifier
    return redirect(auth_url)


@auth_bp.get("/auth/callback")
def callback():
    flow = make_flow()
    flow.code_verifier = session.get("code_verifier")
    flow.fetch_token(authorization_response=request.url)
    credentials = flow.credentials
    info = id_token.verify_oauth2_token(
        credentials.id_token, google_requests.Request(), os.environ["GOOGLE_CLIENT_ID"]
    )
    session["user_id"] = info["sub"]
    session["email"] = info["email"]
    return redirect("/")


@auth_bp.get("/auth/logout")
def logout():
    session.clear()
    return redirect("/")


@auth_bp.get("/auth/me")
def me():
    if "user_id" not in session:
        return jsonify({"authenticated": False})
    return jsonify({"authenticated": True, "userId": session["user_id"], "email": session["email"]})
