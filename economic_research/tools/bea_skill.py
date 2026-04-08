#  Copyright 2025 Google LLC. This software is provided as-is, without warranty or representation.
"""ADK Skill: Bureau of Economic Analysis (BEA). Regional & National GDP/Income."""

import json
import os

import requests
from economic_research.tools.common.geo_utils import city_to_fips

# BEA API key from environment
h_key = os.getenv("BEA_API_KEY", "").strip()
BEA_API_KEY = h_key.replace('"', "").replace("'", "")


def fetch_bea_regional_data(
    metro_names: list[str], report_type: str = "GDP"
) -> str:
    """
    Fetches regional economic data (GDP or Personal Income) directly from the BEA API.
    Returns data for the last 5 available years.
    Essential for high-fidelity regional economic health assessments.
    """
    if not BEA_API_KEY:
        return json.dumps(
            {"ERROR": "BEA_API_KEY not found in environment."}, indent=2
        )

    try:
        results = []
        for city in metro_names:
            # Grounding: Clean names for robust mapping (handle 'MSA', 'TX', etc)
            city_clean = city.lower().replace(" msa", "").split(",")[0].strip()
            fips = city_to_fips(city_clean)

            if fips:
                # Live BEA API Call
                # Dataset: Regional (CAGDP9 = Real GDP by County)
                url = (
                    f"https://apps.bea.gov/api/data?UserID={BEA_API_KEY}"
                    f"&method=GetData&DataSetName=Regional"
                    f"&TableName=CAGDP9"
                    f"&GeoFIPS={fips}"
                    f"&LineCode=1"
                    f"&Year=ALL"  # Get the most recent available year
                    f"&ResultFormat=JSON"
                )

                response = requests.get(url, timeout=12)
                if response.status_code == 200:
                    data = response.json()
                    try:
                        # Parse BEA's nested Results.Data structure
                        val_entries = (
                            data.get("BEAAPI", {})
                            .get("Results", {})
                            .get("Data", [])
                        )
                        if val_entries:
                            # Sort by year to ensure order and take last 5 years to reduce payload
                            val_entries.sort(key=lambda x: x.get("TimePeriod", ""))
                            for entry in val_entries[-5:]:
                                val = entry["DataValue"]
                                year = entry["TimePeriod"]

                                val_float = float(val.replace(',', ''))
                                # API returns value in Thousands, convert to Millions
                                val_millions = val_float / 1000
                                results.append(
                                    {
                                        "Region": city,
                                        "GeoName": entry.get("GeoName", ""),
                                        "FIPS": entry.get("GeoFips", ""),
                                        "Geographic Level": "County",
                                        "Metric": f"Real {report_type} (Millions $)",
                                        "Value": f"${val_millions:,.2f}",
                                        "Year": year,
                                        "Source": "Bureau of Economic Analysis (BEA) Live API",
                                    }
                                )
                        else:
                            results.append(
                                {
                                    "City": city,
                                    "Status": "No data items in BEA response.",
                                }
                            )
                    except Exception as e:
                        results.append(
                            {"City": city, "Status": f"Parsing Error: {e!s}"}
                        )
                else:
                    results.append(
                        {
                            "City": city,
                            "Status": f"BEA API Failure ({response.status_code})",
                        }
                    )
            else:
                results.append(
                    {
                        "City": city,
                        "Status": "MSA FIPS not found in Grounded Registry.",
                    }
                )

        return json.dumps(results, indent=2)

    except Exception as e:
        return json.dumps({"ERROR": str(e)}, indent=2)
