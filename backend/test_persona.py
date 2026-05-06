import requests
import json

url = "http://localhost:8000/persona"

try:
    response = requests.get(url)
    print("Persona:", response.json())
except Exception as e:
    print("Error:", e)
