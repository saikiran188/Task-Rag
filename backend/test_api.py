import requests
import json

url = "http://localhost:8000/query"
payload = {"query": "What are the user's habits?"}
headers = {"Content-Type": "application/json"}

try:
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print("Response:", response.json())
except Exception as e:
    print("Error:", e)
