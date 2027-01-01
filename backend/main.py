import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import firebase_admin
from firebase_admin import credentials, firestore
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from stocks import get_prices, update_stock_prices

async def stock_update_loop(interval_seconds: int = 10):
    while True:
        try:
            await asyncio.to_thread(update_stock_prices)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"Error updating stock prices: {e}")
        await asyncio.sleep(interval_seconds)

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(stock_update_loop(10))
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_headers=["*"],
    allow_methods=["*"],
)

cred = credentials.Certificate("finance-simulation-4784a-firebase-adminsdk-fbsvc-1e1c419ff3.json")
main_app = firebase_admin.initialize_app(cred, name="main-app")  # Maybe refactor later to only use one app
db = firestore.client(app=main_app)
ph = PasswordHasher()

class User(BaseModel):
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

def log_in(username: str, password: str) -> tuple:
    doc = db.collection("users").document(username).get()

    if not doc.exists:
        return (False, "User does not exist")

    data = doc.to_dict() or {}
    stored_hash = data.get("password")

    if not stored_hash:
        return (False, "Password is incorrect")

    try:
        ph.verify(stored_hash, password)
        return (True, "Logged in successfully")
    except VerifyMismatchError:
        return (False, "Password is incorrect")

@app.post("/createUser", status_code=201)
def run_create_user(payload: User):
    username = payload.username.strip().lower()
    hashed = ph.hash(payload.password)

    if not create_user(username, hashed):
        raise HTTPException(status_code=409, detail="Username already exists")

    return {"created": True, "username": username}

@app.post("/logIn", status_code=200)
def process_log_in(payload: User):
    username = payload.username.strip().lower()
    password = payload.password

    status = log_in(username, password)
    if not status[0]:
        raise HTTPException(status_code=409, detail="Either the username or password is incorrect")

    return {"logged in": True, "username": username}

@app.get("/getPrices", status_code=200)
def process_get_prices():
    return get_prices()