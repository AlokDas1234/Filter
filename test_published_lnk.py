import pandas as pd
import requests
from django.shortcuts import render
from io import StringIO
import time

# Corrected Google Sheet CSV link
GOOGLE_SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vShjv-WPOGgDcKQgulzFBe0sIA0Dz-wL6rCzakEHMQFnOUdyTDIB45GllUDcf8Jpk9g1rCfWDXwtMFL/pub?gid=0&single=true&output=csv"

def index(request):
    try:
        # Add a cache-buster to force refresh
        sheet_url = f"{GOOGLE_SHEET_URL}&cacheBuster={int(time.time())}"
        print("Fetching data from:", sheet_url)  # Debugging

        # Fetch data from Google Sheets
        response = requests.get(sheet_url)
        print("HTTP Status Code:", response.status_code)  # Debugging

        # Check response content
        print("Response Content:", response.text[:5000])  # Print first 500 characters

        response.raise_for_status()  # Raise an error for invalid response

        # Convert CSV data into a DataFrame
        df = pd.read_csv(StringIO(response.text))
        print("DataFrame Loaded:", df.shape)  # Debugging: Print DataFrame shape

        # Convert DataFrame to list of dictionaries
        data = df.to_dict(orient="records")

    except Exception as e:
        data = []
        print("Error loading Google Sheet:", e)

    return render(request, "index_.html", {"page_obj": data})
