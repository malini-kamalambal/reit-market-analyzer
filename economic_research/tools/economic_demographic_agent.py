#  Copyright 2025 Google LLC. This software is provided as-is, without warranty or representation.
"""ADK Skill: Economic & Demographic Data Combiner (FRED, BEA, Census, HUD)."""

import json
import os
import re
import requests
from fredapi import Fred
from pydantic import BaseModel, Field

from economic_research.tools.fred_skill import fetch_regional_macro_stats
from economic_research.tools.bea_skill import fetch_bea_regional_data
from economic_research.tools.hud_skill import analyze_housing_affordability
from economic_research.tools.census_skill import fetch_census_education_stats
from economic_research.tools.common.geo_utils import city_to_fips

class EconomicDemographicRequest(BaseModel):
    city_names: list[str] = Field(
        ...,
        description="List of city names to fetch economic and demographic data for.",
    )

def get_economic_indicators(city_names: list[str]) -> str:
    """
    Fetches combined economic indicators: GDP, Education, Housing Affordability, and Migration.
    Connects to FRED, BEA, Census, and HUD skills.
    """
    results = []
    
    fred_key = os.getenv("FRED_API_KEY")
    fred = Fred(api_key=fred_key) if fred_key else None

    for city in city_names:
        city_clean = city.split(",")[0].strip()
        
        # 1. GDP Data (from BEA or FRED)
        gdp_data = "N/A"
        try:
            gdp_res = json.loads(fetch_bea_regional_data([city_clean], report_type="GDP"))
            if isinstance(gdp_res, list) and len(gdp_res) > 0:
                gdp_data = gdp_res[0].get("Value", "N/A")
        except Exception:
            pass
            
        # 2. Education Data (from Census)
        edu_data = "N/A"
        try:
            edu_res = json.loads(fetch_census_education_stats([city_clean]))
            if isinstance(edu_res, list) and len(edu_res) > 0:
                edu_data = edu_res[0].get("Value", "N/A")
        except Exception:
            pass

        # 3. Cost of Living / Housing Affordability (from HUD)
        # HUD needs county FIPS. We can use a simplified mapping or fallback.
        # Let's try to get FIPS from census_skill mapping if we can access it, 
        # or just use a fallback for known cities.
        harness_hud = "N/A"
        fips = city_to_fips(city_clean)
        if fips:
            try:
                hud_res = json.loads(analyze_housing_affordability(fips))
                harness_hud = hud_res.get("Rent_to_Income_Ratio", "N/A")
            except Exception:
                pass

        # 4. Net Migration Trends (from FRED search)
        migration_data = "N/A"
        if fred:
            try:
                search_query = f"{city_clean} net migration"
                search_results = fred.search(search_query)
                if not search_results.empty:
                    series_id = search_results.iloc[0].name
                    data_series = fred.get_series(series_id)
                    if not data_series.empty:
                        latest_val = data_series.iloc[-1]
                        latest_date = data_series.index[-1].strftime("%Y")
                        migration_data = f"{latest_val:,.0f} (Year: {latest_date})"
            except Exception:
                pass

        # 5. Population Growth (from FRED search)
        pop_data = "N/A"
        if fred:
            try:
                search_query = f"{city_clean} population"
                search_results = fred.search(search_query)
                if not search_results.empty:
                    series_id = search_results.iloc[0].name
                    pop_series = fred.get_series(series_id)
                    if not pop_series.empty:
                        latest_val = pop_series.iloc[-1]
                        latest_year = pop_series.index[-1].year
                        target_year = latest_year - 15
                        
                        # Find data for target_year
                        old_data = pop_series[pop_series.index.year == target_year]
                        if not old_data.empty:
                            old_val = old_data.iloc[0]
                            growth = ((latest_val - old_val) / old_val) * 100
                            pop_data = f"{growth:.1f}% (from {target_year} to {latest_year})"
                        else:
                            # Fallback to earliest available
                            old_val = pop_series.iloc[0]
                            old_year = pop_series.index[0].year
                            growth = ((latest_val - old_val) / old_val) * 100
                            pop_data = f"{growth:.1f}% (from {old_year} to {latest_year})"
            except Exception:
                pass

        results.append({
            "City": city_clean,
            "Real GDP": gdp_data,
            "Bachelor's Degree or Higher": edu_data,
            "Rent-to-Income Ratio (Housing Burden)": harness_hud,
            "Net Migration (Latest available)": migration_data,
            "Population Growth": pop_data,
            "Source": "Combined from FRED, BEA, Census, and HUD"
        })

    return json.dumps(results, indent=2)
