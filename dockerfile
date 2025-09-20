FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# default command (overridden by docker-compose for producer/consumer)
CMD ["python", "producer.py"]
