from sqlalchemy.orm import Session
from sqlalchemy import func
import models, schemas

# def get_messages(db: Session, limit: int = 50):
#     return db.query(models.Message).order_by(models.Message.timestamp.desc()).limit(limit).all()


def get_messages(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.Message).offset(skip).limit(limit).all()

def get_sentiment_stats(db: Session):
    stats = (
        db.query(models.Message.sentiment, func.count(models.Message.sentiment))
        .group_by(models.Message.sentiment)
        .all()
    )

    # return {str(sentiment).lower(): count for sentiment, count in stats if sentiment}
    result = {"positive": 0, "negative": 0, "neutral": 0}
    for sentiment, count in stats:
        if sentiment:
            result[sentiment.lower()] = count
    return result

# def get_trends(db: Session):
#     return (
#         db.query(func.date_trunc("minute", models.Message.timestamp).label("minute"),
#                  models.Message.sentiment,
#                  func.count(models.Message.id))
#         .group_by("minute", models.Message.sentiment)
#         .order_by("minute")
#         .all()
#     )

def get_trends(db: Session):
    rows = (
        db.query(
            func.date_trunc("minute", models.Message.timestamp).label("minute"),
            models.Message.sentiment,
            func.count(models.Message.id)
        )
        .group_by("minute", models.Message.sentiment)
        .order_by("minute")
        .all()
    )

    # Convert rows into JSON-serializable format
    trends = []
    for minute, sentiment, count in rows:
        trends.append({
            "minute": minute.isoformat(),   # convert datetime → string
            "sentiment": sentiment.lower(),
            "count": count
        })
    return trends
