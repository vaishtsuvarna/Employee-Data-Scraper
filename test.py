import pytest
from scraper import download_file, parse_data
import pandas as pd
import io

@pytest.fixture
def sample_csv():
    return b'user id,first name,last name,sex,email,job title,phone number\n1,John,Doe,M,john@test.com,Engineer,123456'

@pytest.fixture
def invalid_content():
    return b'Invalid garbage data'

def test_case1_csv_download(mocker):
    """Test Case 1: Verify CSV File Download"""
    mock_resp = mocker.Mock()
    mock_resp.status_code = 200
    mock_resp.content = b'valid,csv,data'
    mocker.patch('requests.get', return_value=mock_resp)
    content = download_file('test_url')
    assert content is not None
    assert len(content) > 0

def test_case2_csv_extraction(sample_csv):
    """Test Case 2: Verify CSV File Extraction"""
    _, col_map = parse_data(sample_csv)
    assert col_map['user id'] is not None
    assert 'first name' in col_map.values()

def test_case3_file_type_format(sample_csv, invalid_content):
    """Test Case 3: Validate File Type and Format"""
    df, _ = parse_data(sample_csv)
    assert isinstance(df, pd.DataFrame)
    df_invalid, _ = parse_data(invalid_content)
    assert df_invalid is None  # Fallback fail

def test_case4_data_structure(sample_csv):
    """Test Case 4: Validate Data Structure"""
    df, col_map = parse_data(sample_csv)
    expected = ['user id', 'first name', 'last name']
    assert all(col_map.get(f) for f in expected)

def test_case5_missing_data():
    """Test Case 5: Handle Missing or Invalid Data"""
    csv_missing = b'name,age\nJohn,30'
    df, col_map = parse_data(csv_missing)
    assert col_map['user id'] is None  # Missing logged

