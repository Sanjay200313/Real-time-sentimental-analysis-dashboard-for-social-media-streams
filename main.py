# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/")
# def root():
#     return {"status": "fastapi placeholder"}




# main.py
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import models, schemas, crud
from database import engine, Base, get_db

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def root():
    return {"status": "FastAPI running ✅"}

@app.get("/messages")
def read_messages(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    messages = crud.get_messages(db, skip=skip, limit=limit)
    result = []
    for msg in messages:
        d = {
            "id": str(msg.id),
            "text": msg.text,
            "sentiment": msg.sentiment,
            "timestamp": msg.timestamp.isoformat() if msg.timestamp else None
        }
        result.append(d)
    return result

# @app.get("/stats")
# def sentiment_stats(db: Session = Depends(get_db)):
#     return crud.get_sentiment_counts(db)

@app.get("/stats", response_model=schemas.SentimentStats)
def sentiment_stats(db: Session = Depends(get_db)):
    return crud.get_sentiment_stats(db)  # make sure crud function is named correctly


@app.get("/trends")
def read_trends(db: Session = Depends(get_db)):
    return crud.get_trends(db)