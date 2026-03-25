import json
import asyncio
import aiohttp
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
API_KEY = os.getenv("API_KEY")

# Load orders
def load_orders():
    with open("orders.json", "r") as file:
        return json.load(file)

# Save updated orders
def save_orders(orders):
    with open("orders_updated.json", "w") as file:
        json.dump(orders, file, indent=2)

# Fetch weather (ASYNC)
async def fetch_weather(session, city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    
    try:
        async with session.get(url) as response:
            data = await response.json()

            if response.status != 200:
                print(f" Error for {city}: {data.get('message')}")
                return None

            return data

    except Exception as e:
        print(f" Exception for {city}: {e}")
        return None

# FINAL DELAY LOGIC (EXPANDED + WORKING)
def is_delayed(weather):
    if not weather or "weather" not in weather:
        return False
    
    condition = weather["weather"][0]["description"].lower()
    print("🌦 Condition:", condition)

    # Expanded conditions to ensure real-world triggering
    return any(word in condition for word in [
        "rain", "snow", "storm", "drizzle",
        "cloud", "overcast", "smoke", "haze", "fog"
    ])

# Generate AI apology message
def generate_message(customer, city, condition):
    return f"Hi {customer}, your order to {city} is delayed due to {condition}. We appreciate your patience!"

# Main async function
async def process_orders(orders):
    async with aiohttp.ClientSession() as session:

        print("\n Fetching weather data...\n")

        # PARALLEL API CALLS
        tasks = [fetch_weather(session, order["city"]) for order in orders]
        results = await asyncio.gather(*tasks)

        for i, order in enumerate(orders):
            weather = results[i]

            if weather and "weather" in weather:
                condition = weather["weather"][0]["description"]
                print(f"{order['city']} → {condition}")

                if is_delayed(weather):
                    order["status"] = "Delayed"

                    message = generate_message(
                        order["customer"],
                        order["city"],
                        condition
                    )

                    print(message)

                else:
                    print(f" No delay for {order['city']}")

            else:
                print(f" Skipping invalid city: {order['city']}")

# Entry point
if __name__ == "__main__":
    orders = load_orders()

    asyncio.run(process_orders(orders))

    save_orders(orders)

    print("\n Processing complete!")
    print(" Check 'orders_updated.json' for updated results\n")

    # Print final output
    print(json.dumps(orders, indent=2))