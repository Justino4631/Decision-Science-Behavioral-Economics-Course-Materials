from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import firebase_admin
from firebase_admin import credentials, firestore
from argon2 import PasswordHasher

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_headers=["*"],
    allow_methods=["*"],
)

cred = credentials.Certificate("finance-simulation-4784a-firebase-adminsdk-fbsvc-1e1c419ff3.json")
firebase_admin.initialize_app(cred)
db = firestore.client()
ph = PasswordHasher()

class CreateUser(BaseModel):
    username: str
    password: str

def create_user(username: str, password_hash: str) -> bool:
    doc_ref = db.collection("users").document(username)

    if doc_ref.get().exists:
        return False

    doc_ref.set({
        "password": password_hash,
    })
    return True

@app.post("/createUser", status_code=201)
def run_create_user(payload: CreateUser):
    username = payload.username.strip().lower()
    hashed = ph.hash(payload.password)

    if not create_user(username, hashed):
        raise HTTPException(status_code=409, detail="Username already exists")

    return {"created": True, "username": username}