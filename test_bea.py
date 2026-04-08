import requests
import os
import json

BEA_API_KEY = "0E9BE893-383B-455E-A8E1-66E14E95DB81"

for fips in ["48113", "06075"]:
    url = (
        f"https://apps.bea.gov/api/data?UserID={BEA_API_KEY}"
        f"&method=GetData&DataSetName=Regional"
        f"&TableName=CAGDP9"
        f"&GeoFIPS={fips}"
        f"&LineCode=1"
        f"&Year=ALL"
        f"&ResultFormat=JSON"
    )

    try:
        response = requests.get(url, timeout=12)
        print(f"FIPS: {fips}, Status Code: {response.status_code}")
        data = response.json()
        if "BEAAPI" in data and "Results" in data["BEAAPI"]:
            results = data["BEAAPI"]["Results"]
            if "Data" in results:
                data_list = results["Data"]
                for item in data_list:
                    if item["TimePeriod"] in ["2022", "2023", "2024"]:
                        print(f"  Year: {item['TimePeriod']}, Value: {item['DataValue']}, Unit: {item['CL_UNIT']}")
            else:
                 print(f"  No Data in results. Message: {results.get('Error', {}).get('APIErrorDescription', 'No error desc')}")
        else:
            print(f"  Invalid response structure. Error: {data.get('BEAAPI', {}).get('Results', {}).get('Error', {}).get('APIErrorDescription', 'No error desc')}")
    except Exception as e:
        print(f"  Error: {e}")
