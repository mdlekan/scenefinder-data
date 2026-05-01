import json
import time
import random
from confluent_kafka import Producer
from geopy.distance import geodesic

# --- CONFIGURATION ---
# Your "Home Base" in Lakewood
LAKEWOOD_HQ = (39.7047, -105.0814)

conf = {'bootstrap.servers': 'localhost:9092'}
producer = Producer(conf)

def delivery_report(err, msg):
    if err is not None:
        print(f"❌ Message delivery failed: {err}")
    else:
        print(f"✅ Ping delivered to {msg.topic()} [{msg.partition()}]")

def generate_ping(is_fraud=False):
    if is_fraud:
        # Simulate an "Impossible Travel" event (London, UK)
        current_lat_lon = (51.5074, -0.1278)
        location_name = "London, UK"
    else:
        # Normal spot near Lakewood (Bear Creek Lake Park)
        # We add a tiny bit of random jitter so it's not the exact same spot
        lat_jitter = random.uniform(-0.01, 0.01)
        lon_jitter = random.uniform(-0.01, 0.01)
        current_lat_lon = (39.6600 + lat_jitter, -105.1500 + lon_jitter)
        location_name = "Bear Creek Area"

    # Calculate distance (This is the "Analytical" Feature Engineering)
    dist = geodesic(LAKEWOOD_HQ, current_lat_lon).miles

    return {
        "user_id": "painter_mike_123",
        "location": location_name,
        "lat": current_lat_lon[0],
        "lon": current_lat_lon[1],
        "distance_miles": round(dist, 2),
        "is_local": dist < 20, 
        "timestamp": time.time()
    }

# --- MAIN LOOP ---
print("🚀 Scenefinder Ping Service Started...")
print("Check Kafka UI at http://localhost:8081 to see the stream.")

try:
    while True:
        # 10% chance of a "Fraud" ping
        fraud_trigger = random.random() < 0.1
        ping = generate_ping(is_fraud=fraud_trigger)
        
        print(f"📡 Sending ping: {ping['location']} ({ping['distance_miles']} miles away)")

        producer.produce(
            'scenefinder-pings', 
            key=ping['user_id'], 
            value=json.dumps(ping), 
            callback=delivery_report
        )
        
        # poll(0) triggers the callbacks for delivery reports
        producer.poll(0)
        time.sleep(5) 

except KeyboardInterrupt:
    print("\n🛑 Stopping Producer...")
finally:
    producer.flush()