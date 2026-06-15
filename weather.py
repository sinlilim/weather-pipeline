import requests
import json
from datetime import datetime
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv
import os

load_dotenv()

# Weather API credentials
API_KEY = os.getenv('WEATHER_APIKEY')
CITY = 'London'
URL = f'http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric'

# Azure Blob Storage credentials
AZURE_CONNECTION_STRING = os.getenv('AZURE_CONNECTION_STRING')
CONTAINER_NAME = 'weather-data'

if not API_KEY or not AZURE_CONNECTION_STRING:
    print("Missing API key or Azure connection string. Check your .env file.")
    exit(1)

# Fetch weather data
try:
    response = requests.get(URL)
    response.raise_for_status()
    weather_data = response.json()
except Exception as e:
    print(f"Error fetching weather data: {e}")
    exit(1)

# Save weather data to a local JSON file
filename = f"weather_{CITY}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.json"
with open(filename, 'w') as f:
    json.dump(weather_data, f)

# Upload to Azure Blob Storage
try:
    blob_service_client = BlobServiceClient.from_connection_string(AZURE_CONNECTION_STRING)
    blob_client = blob_service_client.get_blob_client(container=CONTAINER_NAME, blob=filename)
    with open(filename, "rb") as data:
        blob_client.upload_blob(data, overwrite=True)
    print(f"Uploaded {filename} to Azure Blob Storage.")
except Exception as e:
    print(f"Error uploading to Azure Blob Storage: {e}")
    exit(1)

# Optional: Remove local file
# os.remove(filename)