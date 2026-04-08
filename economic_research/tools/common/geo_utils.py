#  Copyright 2025 Google LLC. This software is provided as-is, without warranty or representation.
"""Common geographic utilities."""

import json
import os
import re
import requests

def city_to_fips(city_name: str) -> str:
    """
    Resolves a city name to a 5-digit County FIPS code.
    Checks a hardcoded list first, then falls back to Google Search (Serper).
    """
    hardcoded_map = {
        "austin": "48453",
        "raleigh": "37183",
        "seattle": "53033",
        "nashville": "47037",
        "denver": "08031",
        "miami": "12086",
        "tampa": "12057",
        "san francisco": "06075",
        "dallas": "48113",
    }
    
    city_clean = city_name.lower().replace(" county", "").split(",")[0].strip()
    if city_clean in hardcoded_map:
        return hardcoded_map[city_clean]
        
    # Fallback to Serper Search
    serper_key = os.getenv("SERPER_API_KEY")
    if not serper_key:
        return "N/A"
        
    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": serper_key, "Content-Type": "application/json"}
    payload = json.dumps({"q": f"County FIPS code for {city_clean}"})
    
    try:
        response = requests.post(url, headers=headers, data=payload, timeout=12)
        if response.status_code == 200:
            data = response.json()
            organic = data.get("organic", [])
            for item in organic[:5]:
                snippet = item.get("snippet", "")
                # Look for a 5-digit number
                match = re.search(r'\b\d{5}\b', snippet)
                if match:
                    return match.group(0)
    except Exception:
        pass
        
    return "N/A"
