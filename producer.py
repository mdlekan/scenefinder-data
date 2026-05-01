import json
import time
import random
from confluent_kafka import Producer
from geopy.distance import geodesic

# Home base — Lakewood, CO
HOME_COORDS = (39.7047, -105.0814)
TOPIC = 'scenefinder-pings'

# Kafka configuration
producer = Producer({'bootstrap.servers': 'localhost:9092'})

def delivery_report(err, msg):
    if err is not None:
        print(f"❌ Delivery failed: {err}")
    else:
        print(f"✅ Delivered to {msg.topic()} [partition {msg.partition()}]")

def generate_ping(is_fraud=False):
    if is_fraud:
        # Impossible travel — London
        coords = (51.5074, -0.1278)
        location = "London, UK"
    else:
        # Normal — Bear Creek area with small random jitter
        coords = (
            39.6600 + random.uniform(-0.01, 0.01),
            -105.1500 + random.uniform(-0.01, 0.01)
        )
        location = "Bear Creek Area, CO"

    distance = geodesic(HOME_COORDS, coords).miles

    return {
        "user_id":        "painter_mike_123",
        "location":       location,
        "lat":            round(coords[0], 6),
        "lon":            round(coords[1], 6),
        "distance_miles": round(distance, 2),
        "is_local":       distance < 20,
        "timestamp":      time.time()
    }

# Main loop
print("🚀 SceneFinder Ping Producer Started")
print(f"📡 Publishing to topic: {TOPIC}")
print("🌐 Kafka UI: http://localhost:8081")
print("Press Ctrl+C to stop\n")

try:
    while True:
        is_fraud = random.random() < 0.1      # 10% chance of fraud
        ping = generate_ping(is_fraud=is_fraud)

        print(f"📡 Sending: {ping['location']} — {ping['distance_miles']} miles away"
              f" {'🚨 FRAUD' if not ping['is_local'] else '✅ normal'}")

        producer.produce(
            TOPIC,
            key=ping['user_id'],
            value=json.dumps(ping),
            callback=delivery_report
        )
        producer.poll(0)
        time.sleep(5)

except KeyboardInterrupt:
    print("\n🛑 Stopping producer...")
finally:
    producer.flush()
    print("Done.")