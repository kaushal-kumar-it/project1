"""
Tests for the data quality rule engine.
"""

import pytest
import pandas as pd
from src.quality.rules import (
    NonNullRule,
    NoDuplicatesRule,
    NonNegativeRule,
    DateParseableRule,
    DateRangeRule
)


def test_non_null_rule():
    """Test non-null validation rule."""
    df = pd.DataFrame({
        'id': [1, 2, 3, None],
        'name': ['a', 'b', None, 'd'],
        'value': [10, 20, 30, 40]
    })
    
    rule = NonNullRule({'rule_type': 'non_null', 'columns': ['id', 'name']})
    passing, failing = rule.validate(df)
    
    assert len(passing) == 2  # Only rows 0 and 1 pass
    assert len(failing) == 2  # Rows 2 and 3 fail
    assert 'rejection_reason' in failing.columns


def test_no_duplicates_rule():
    """Test no-duplicates validation rule."""
    df = pd.DataFrame({
        'id': [1, 2, 2, 3],
        'value': [10, 20, 20, 30]
    })
    
    rule = NoDuplicatesRule({'rule_type': 'no_duplicates', 'columns': ['id']})
    passing, failing = rule.validate(df)
    
    assert len(passing) == 2  # Rows with id 1 and 3
    assert len(failing) == 2  # Both rows with id 2


def test_non_negative_rule():
    """Test non-negative validation rule."""
    df = pd.DataFrame({
        'quantity': [10, -5, 0, 20],
        'price': [100, 200, -50, 150]
    })
    
    rule = NonNegativeRule({'rule_type': 'non_negative', 'columns': ['quantity', 'price']})
    passing, failing = rule.validate(df)
    
    assert len(passing) == 2  # Rows 0 and 3
    assert len(failing) == 2  # Rows 1 and 2


def test_date_parseable_rule():
    """Test date parseable validation rule."""
    df = pd.DataFrame({
        'date_col': ['2024-01-01', '2024-12-31', 'invalid-date', '2024/05/15']
    })
    
    rule = DateParseableRule({'rule_type': 'date_parseable', 'column': 'date_col'})
    passing, failing = rule.validate(df)
    
    assert len(passing) == 3  # All except 'invalid-date'
    assert len(failing) == 1


def test_date_range_rule():
    """Test date range validation rule."""
    df = pd.DataFrame({
        'date_col': ['2015-01-01', '2018-06-15', '2025-12-31', '2010-01-01']
    })
    
    rule = DateRangeRule({
        'rule_type': 'date_range',
        'column': 'date_col',
        'min_date': '2014-01-01',
        'max_date': '2020-12-31'
    })
    passing, failing = rule.validate(df)
    
    assert len(passing) == 2  # 2015 and 2018
    assert len(failing) == 2  # 2025 and 2010


def test_quality_score_calculation():
    """Test quality score calculation."""
    from src.quality.scorer import calculate_quality_score
    
    validation_stats = {
        'table1': {'original_count': 100, 'final_count': 95},
        'table2': {'original_count': 200, 'final_count': 180}
    }
    
    score = calculate_quality_score(validation_stats)
    
    # (95 + 180) / (100 + 200) * 100 = 91.67%
    assert score == pytest.approx(91.67, rel=0.01)
