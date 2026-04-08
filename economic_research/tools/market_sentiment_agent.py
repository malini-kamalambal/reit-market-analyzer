#  Copyright 2025 Google LLC. This software is provided as-is, without warranty or representation.
"""ADK Skill: Market Sentiment Data (via NewsAPI)."""

import json
import os
import requests
from pydantic import BaseModel, Field

class SentimentRequest(BaseModel):
    query: str = Field(
        ...,
        description="Query to search for news sentiment (e.g. 'Austin hotel market').",
    )
    language: str = Field("en", description="Language for news search.")

def get_market_sentiment(query: str, language: str = "en") -> str:
    """
    Searches for recent news and articles related to a specific market and provides data for sentiment analysis.
    Uses NewsAPI.
    """
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        return json.dumps({"ERROR": "NEWS_API_KEY not found in environment."}, indent=2)

    url = f"https://newsapi.org/v2/everything?q={query}&language={language}&sortBy=relevancy&pageSize=8&apiKey={api_key}"

    try:
        response = requests.get(url, timeout=12)
        if response.status_code == 200:
            data = response.json()
            articles = data.get("articles", [])

            if not articles:
                return json.dumps({"Status": f"No recent news found for query: {query}"}, indent=2)

            results = []
            for art in articles:
                results.append(
                    {
                        "Title": art["title"],
                        "Source": art["source"]["name"],
                        "PublishedAt": art["publishedAt"],
                        "Description": art["description"][:150] + "..."
                        if art["description"]
                        else "N/A",
                    }
                )

            return json.dumps(results, indent=2)
        else:
            return json.dumps({"ERROR": f"NewsAPI failure ({response.status_code})"}, indent=2)

    except Exception as e:
        return json.dumps({"ERROR": f"Request failed: {e!s}"}, indent=2)
