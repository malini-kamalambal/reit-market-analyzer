#  Copyright 2025 Google LLC. This software is provided as-is, without warranty or representation.
"""ADK Skill: Hotel Market Data (via Serper Search)."""

import json
import os
import requests
from pydantic import BaseModel, Field

class HotelMarketRequest(BaseModel):
    city_names: list[str] = Field(
        ...,
        description="List of city names to search hotel market data for.",
    )

def search_hotel_market_data(city_names: list[str]) -> str:
    """
    Performs a Google Search for hotel RevPAR growth and new hotel supply pipeline.
    Uses Serper.dev API.
    """
    serper_key = os.getenv("SERPER_API_KEY")
    if not serper_key:
        return json.dumps({"ERROR": "SERPER_API_KEY not found in environment."}, indent=2)

    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": serper_key, "Content-Type": "application/json"}
    
    results = []

    for city in city_names:
        city_clean = city.split(",")[0].strip()
        
        queries = [
            f"hotel RevPAR growth in {city_clean}",
            f"new hotel supply pipeline in {city_clean}"
        ]
        
        city_results = {"City": city_clean}
        
        for query in queries:
            payload = json.dumps({"q": query})
            try:
                response = requests.post(url, headers=headers, data=payload, timeout=12)
                if response.status_code == 200:
                    data = response.json()
                    organic = data.get("organic", [])
                    snippets = [item.get("snippet", "") for item in organic[:3]]
                    city_results[query] = snippets
                else:
                    city_results[query] = [f"Error: HTTP {response.status_code}"]
            except Exception as e:
                city_results[query] = [f"Exception: {e!s}"]
                
        results.append(city_results)

    return json.dumps(results, indent=2)
