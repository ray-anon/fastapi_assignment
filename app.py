from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4

app = FastAPI(title="Wallet APIs")


class User(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    wallet_balance: float = 0.0

class UserCreate(BaseModel):
    name: str
    email: str
    phone: str

class WalletUpdate(BaseModel):
    amount: float

class Transaction(BaseModel):
    id: str
    user_id: str
    amount: float


users_db: dict[str, User] = {}
transactions_db: List[Transaction] = []



# List Users
@app.get("/users", response_model=List[User])
def list_users():
    return list(users_db.values())


# Create User 
@app.post("/users", response_model=User)
def create_user(user: UserCreate):
    user_id = str(uuid4())
    new_user = User(id=user_id, **user.dict())
    users_db[user_id] = new_user
    return new_user


#  Update Wallet
@app.put("/users/{user_id}/wallet", response_model=User)
def update_wallet(user_id: str, wallet_update: WalletUpdate):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = users_db[user_id]
    user.wallet_balance += wallet_update.amount


    tx = Transaction(id=str(uuid4()), user_id=user_id, amount=wallet_update.amount)
    transactions_db.append(tx)

    users_db[user_id] = user
    return user


# Fetch Transactions
@app.get("/users/{user_id}/transactions", response_model=List[Transaction])
def fetch_transactions(user_id: str):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return [tx for tx in transactions_db if tx.user_id == user_id]
