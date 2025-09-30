from fastapi import FastAPI, Depends, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import shutil, os
import models
import database

from passlib.hash import bcrypt

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# User registration
@app.post("/register")
def register(username: str = Form(...), email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    hashed_pw = bcrypt.hash(password)
    user = models.User(username=username, email=email, password_hash=hashed_pw)
    db.add(user)
    db.commit()
    return {"msg": "User registered"}

# User login
@app.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if user and bcrypt.verify(password, user.password_hash):
        return {"msg": "Login successful", "user_id": user.id}
    return {"msg": "Invalid credentials"}

# Upload dataset
@app.post("/upload-dataset")
def upload_dataset(user_id: int = Form(...), file: UploadFile = None, db: Session = Depends(get_db)):
    save_path = f"datasets/{file.filename}"
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    dataset = models.Dataset(filename=file.filename, filepath=save_path, user_id=user_id)
    db.add(dataset)
    db.commit()
    return {"msg": "Dataset uploaded", "dataset_id": dataset.id}
