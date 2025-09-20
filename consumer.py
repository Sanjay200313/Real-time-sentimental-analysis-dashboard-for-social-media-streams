# import os
# import json
# from kafka import KafkaConsumer
# from sqlalchemy import create_engine, Column, String, Text, DateTime
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker
# from textblob import TextBlob  # simple sentiment analysis

# # DB setup
# DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/socialdb")
# engine = create_engine(DATABASE_URL)
# Base = declarative_base()

# class Message(Base):
#     __tablename__ = "messages"
#     id = Column(String, primary_key=True)
#     text = Column(Text)
#     author = Column(String)
#     timestamp = Column(DateTime)
#     hashtags = Column(Text)  # store as comma-separated
#     sentiment = Column(String)  # Positive / Negative / Neutral

# Base.metadata.create_all(engine)
# SessionLocal = sessionmaker(bind=engine)

# # Kafka consumer
# KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")
# KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "social_feed")

# print(f"Consumer connecting to broker {KAFKA_BROKER}, listening to '{KAFKA_TOPIC}' ...")
# consumer = KafkaConsumer(
#     KAFKA_TOPIC,
#     bootstrap_servers=[KAFKA_BROKER],
#     value_deserializer=lambda x: json.loads(x.decode("utf-8")),
#     group_id="sentiment-consumer-group",
#     auto_offset_reset="earliest"
# )

# session = SessionLocal()

# for message in consumer:
#     data = message.value
#     text = data["text"]

#     # Sentiment analysis
#     polarity = TextBlob(text).sentiment.polarity
#     if polarity > 0.1:
#         sentiment = "Positive"
#     elif polarity < -0.1:
#         sentiment = "Negative"
#     else:
#         sentiment = "Neutral"

#     print(f"Consumed: {data} | Sentiment: {sentiment}")

#     # Save to DB
#     msg = Message(
#         id=data["id"],
#         text=text,
#         author=data["author"],
#         timestamp=data["timestamp"],
#         hashtags=",".join(data.get("hashtags", [])),
#         sentiment=sentiment
#     )
#     session.merge(msg)  # merge avoids duplicate key errors
#     session.commit()

import os
import json
from datetime import datetime
from kafka import KafkaConsumer
from sqlalchemy import create_engine, Column, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from textblob import TextBlob

# DB setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/socialdb")
engine = create_engine(DATABASE_URL)
Base = declarative_base()

class Message(Base):
    __tablename__ = "messages"
    id = Column(String, primary_key=True)  # Changed from UUID to String
    text = Column(Text, nullable=False)
    author = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    hashtags = Column(Text)
    sentiment = Column(String, nullable=False)

Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)

# Kafka consumer setup
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "social_feed")

print(f"Consumer connecting to broker {KAFKA_BROKER}, listening to '{KAFKA_TOPIC}' ...")

consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=[KAFKA_BROKER],
    value_deserializer=lambda x: json.loads(x.decode("utf-8")),
    group_id="sentiment-consumer-group",
    auto_offset_reset="earliest"
)

for message in consumer:
    data = message.value
    text = data["text"]

    # Sentiment analysis
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0.1:
        sentiment = "Positive"
    elif polarity < -0.1:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    print(f"Consumed: {data} | Sentiment: {sentiment}")

    # Convert timestamp (numeric or string → datetime)
    ts_raw = data["timestamp"]
    if isinstance(ts_raw, (int, float)):
        try:
            ts = datetime.utcfromtimestamp(ts_raw)
        except Exception as e:
            print("⚠️ Timestamp parse failed, using now():", e)
            ts = datetime.utcnow()
    elif isinstance(ts_raw, str):
        try:
            ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
        except Exception as e:
            print("⚠️ Timestamp parse failed, using now():", e)
            ts = datetime.utcnow()
    else:
        ts = datetime.utcnow()
    print(f"DEBUG: ts type={type(ts)}, value={ts}")

    # Save to DB (new session per message)
    db = SessionLocal()
    try:
        msg = Message(
            id=data["id"],
            text=text,
            author=data["author"],
            timestamp=ts,  # Use converted datetime
            hashtags=",".join(data.get("hashtags", [])) if isinstance(data.get("hashtags"), list) else str(data.get("hashtags", "")),
            sentiment=sentiment
        )
        db.merge(msg)   # upsert to avoid duplicates
        db.commit()
    except Exception as e:
        db.rollback()
        print("❌ Error saving message:", e)
    finally:
        db.close()
