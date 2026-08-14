"""
Tests for the ingestion layer.
"""

import pytest
import pandas as pd
import os
import tempfile
import json
from src.ingestion.ingest import ingest_csv, ingest_json, ingest_raw_data


def test_ingest_csv():
    """Test CSV ingestion."""
    # Create temporary CSV file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("id,name,value\n")
        f.write("1,test,100\n")
        f.write("2,sample,200\n")
        temp_path = f.name
    
    try:
        df = ingest_csv(temp_path, "test_table")
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ['id', 'name', 'value']
        assert df['name'].iloc[0] == 'test'
    finally:
        os.unlink(temp_path)


def test_ingest_json():
    """Test JSON ingestion."""
    # Create temporary JSON file
    test_data = [
        {"id": 1, "name": "test", "value": 100},
        {"id": 2, "name": "sample", "value": 200}
    ]
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_data, f)
        temp_path = f.name
    
    try:
        df = ingest_json(temp_path, "test_table")
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert df['name'].iloc[1] == 'sample'
    finally:
        os.unlink(temp_path)


def test_ingest_csv_missing_file():
    """Test CSV ingestion with missing file."""
    with pytest.raises(FileNotFoundError):
        ingest_csv("/nonexistent/file.csv", "test")


def test_ingest_json_missing_file():
    """Test JSON ingestion with missing file."""
    with pytest.raises(FileNotFoundError):
        ingest_json("/nonexistent/file.json", "test")
