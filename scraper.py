import requests
import pandas as pd
import io
import logging
from typing import Optional
import pytest
import sys

# Logging to file + console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

URL = 'https://drive.google.com/uc?id=1AWPf-pJodJKeHsARQK_RHiNsE8fjPCVK&export=download'
EXPECTED_FIELDS = ['user id', 'first name', 'last name', 'sex', 'email', 'job title', 'phone number']

def download_file(url: str, max_retries: int = 3) -> Optional[bytes]:
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, headers=headers, timeout=30)
            logger.info(f"Download attempt {attempt+1}: HTTP {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200:
                return resp.content
        except Exception as e:
            logger.error(f"Attempt {attempt+1}: {e}")
    logger.critical("Download FAILED after 3 retries")
    return None

def parse_data(content: bytes):
    try:
        df = pd.read_csv(io.BytesIO(content))
        logger.info(f"CSV parsed: {df.shape[0]} rows, {len(df.columns)} cols")
    except:
        try:
            df = pd.read_excel(io.BytesIO(content))
            logger.info(f"Excel parsed: {df.shape[0]} rows, {len(df.columns)} cols")
        except Exception as e:
            logger.error(f"Parse failed: {e}")
            return None, None

    # Normalize columns
    df.columns = [str(c).lower().strip() for c in df.columns]

    # Garbage / unstructured file
    if len(df.columns) <= 1:
        logger.error("Invalid file format: garbage or unstructured data")
        return None, None

    col_map = {}
    for field in EXPECTED_FIELDS:
        match = next(
            (c for c in df.columns if any(k in c for k in field.split())),
            None
        )
        col_map[field] = match

    return df, col_map




def main():
    logger.info("Starting employee data scraper")
    content = download_file(URL)
    if content:
        result = parse_data(content)
        if result:
            df, col_map = result
            df.to_csv('employees.csv', index=False)
            logger.info("SUCCESS: employees.csv saved")
        else:
            logger.error("Parse FAILED")
    logger.info("Scraper complete")

if __name__ == "__main__":
    main()