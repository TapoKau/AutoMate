
import httpx
from dotenv import dotenv_values

config = dotenv_values(".env")

url = config["SUPABASE_URL"].rstrip("/")
endpoint = f"{url}/rest/v1/documents"

keys = {
    "Publishable": config.get("SUPABASE_PUBLISHABLE_KEY"),
    "Secret": config.get("SUPABASE_SECRET_KEY"),
}

for name, key in keys.items():
    if not key:
        print(f"{name}: Missing key")
        continue

    try:
        response = httpx.get(
            endpoint,
            headers={"apikey": key},
            params={"select": "id", "limit": 1},
            timeout=20,
        )

        print(f"\n{name} key test")
        print("HTTP status:", response.status_code)
        print("Request ID:", response.headers.get("sb-request-id"))

        if response.is_success:
            print("Database query successful")
        else:
            print("Response:", response.text)

    except httpx.RequestError as error:
        print("Connection error:", type(error).__name__)