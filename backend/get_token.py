import requests
import json

response = requests.post("http://localhost:8001/api/auth/login", data={"username": "admin@example.com", "password": "admin123"})
if response.status_code == 200:
    token = response.json()["access_token"]
    with open("/tmp/token", "w") as f:
        f.write(token)
    print("Token saved to /tmp/token")
else:
    print(f"Login failed: {response.text}")
