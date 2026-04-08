import pytest
from unittest.mock import patch
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from economic_research.tools.common.geo_utils import city_to_fips

def test_city_to_fips_hardcoded():
    assert city_to_fips("austin") == "48453"
    assert city_to_fips("Dallas") == "48113"
    assert city_to_fips("Miami, FL") == "12086"

def test_city_to_fips_fallback_success():
    mock_response = {
        "organic": [
            {"snippet": "The FIPS code for the county is 06075."},
        ]
    }
    
    with patch('requests.post') as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response
        
        assert city_to_fips("San Francisco") == "06075"

def test_city_to_fips_fallback_failure():
    with patch('requests.post') as mock_post:
        mock_post.return_value.status_code = 500
        
        assert city_to_fips("UnknownCity") == "N/A"

def test_city_to_fips_no_serper_key():
    with patch.dict(os.environ, {"SERPER_API_KEY": ""}):
        assert city_to_fips("UnknownCity") == "N/A"
