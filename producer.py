import praw
import os
import json
import time
from kafka import KafkaProducer

# 🔑 Reddit API credentials
CLIENT_ID = "7ApRCRFC8A2UqOJb1r7IhQ"
CLIENT_SECRET = "hmU_hbTHaPL5uIFtTktPY-9KSqtynA"
USER_AGENT = "sentiment-dashboard:v1.0 (by u/Confident_Review_447)"

# Kafka config
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "social_feed")

# 📥 Initialize Reddit client
reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    user_agent=USER_AGENT,
    username="Confident_Review_447",
    password="SanjaY#99"
)

def fetch_new_posts(subreddit_name="technology", limit=10, producer=None, topic=None):
    """Fetch latest posts from a subreddit and send to Kafka"""
    subreddit = reddit.subreddit(subreddit_name)
    for submission in subreddit.new(limit=limit):
        data = {
            "id": submission.id,
            "title": submission.title,
            "text": submission.selftext,
            "author": str(submission.author),
            "subreddit": subreddit_name,
            "timestamp": submission.created_utc
        }
        if producer and topic:
            try:
                producer.send(topic, data)
                print(f"Produced to Kafka: {submission.id}")
            except Exception as e:
                print(f"Error sending to Kafka: {e}")
        else:
            print(f"Produced: {json.dumps(data, indent=2)}")

if __name__ == "__main__":
    print(f"[DEBUG] Kafka broker address: {KAFKA_BROKER}")
    if not KAFKA_BROKER or KAFKA_BROKER == "localhost:9092":
        raise RuntimeError("Kafka broker address is not set correctly. Should be 'kafka:9092' inside Docker.")
    producer = KafkaProducer(
        bootstrap_servers=[KAFKA_BROKER],
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        retries=5,
        linger_ms=10
    )
    while True:
        fetch_new_posts("technology", limit=30, producer=producer, topic=KAFKA_TOPIC)
        print("Waiting 10 seconds before next fetch...")
        producer.flush()
        time.sleep(10)

## Removed KafkaProducer and fake data generator for local message print testing
