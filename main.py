from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
import logging
from database import engine, SessionLocal
from security import create_access_token, SECRET_KEY, ALGORITHM
from jose import jwt, JWTError
import models

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="System Node API",
    version="1.0.0",
    swagger_ui_parameters={"syntaxHighlight.theme": "obsidian"}
)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

models.Base.metadata.create_all(bind=engine)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


class LoginRequest(BaseModel):
    username: str
    password: str


@app.get("/")
def root():
    return {"status": "system running"}


@app.get("/validate")
def validate(user: dict = Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")

    db = SessionLocal()

    new_record = models.Validation(
        status="approved",
        rule=f"validated by {user['sub']}"
    )

    db.add(new_record)
    db.commit()
    db.close()

    return {"message": "Admin validation successful"}


@app.get("/records")
def get_records():
    db = SessionLocal()
    records = db.query(models.Validation).all()
    db.close()

    return [
        {"id": record.id, "status": record.status, "rule": record.rule}
        for record in records
    ]


def get_or_create_admin():
    db = SessionLocal()
    user = db.query(models.User).filter(models.User.username == "admin").first()
    if not user:
        user = models.User(
            username="admin",
            password="1234",
            role="admin"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    db.close()
    return user


@app.get("/create-user")
def create_user():
    user = get_or_create_admin()
    return {"message": "User created", "username": user.username}


@app.post("/login")
def login(credentials: LoginRequest):
    user = get_or_create_admin()
    if credentials.username != user.username or credentials.password != user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}