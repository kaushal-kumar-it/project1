"""
Data Quality Rule Engine

Validates DataFrames against configurable rules and quarantines failing rows.
Each rule produces: pass count, fail count, and rejected rows with reasons.
"""

import logging
from datetime import datetime
from typing import Dict, List, Tuple, Any
import pandas as pd
import yaml
import os

logger = logging.getLogger(__name__)

RULES_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "rules_config.yaml")


class QualityRule:
    """Base class for data quality rules."""
    
    def __init__(self, rule_config: Dict[str, Any]):
        self.config = rule_config
        self.rule_type = rule_config.get("rule_type")
        self.severity = rule_config.get("severity", "error")
        self.description = rule_config.get("description", "")
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Validate the DataFrame against this rule.
        
        Returns:
            (passing_df, failing_df_with_reasons)
        """
        raise NotImplementedError("Subclasses must implement validate()")


class NonNullRule(QualityRule):
    """Validates that specified columns are not null."""
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        columns = self.config.get("columns", [])
        mask = df[columns].notna().all(axis=1)
        
        passing = df[mask].copy()
        failing = df[~mask].copy()
        
        if not failing.empty:
            failing["rejection_reason"] = f"NULL value in required columns: {columns}"
        
        return passing, failing


class NoDuplicatesRule(QualityRule):
    """Validates that specified columns have no duplicates."""
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        columns = self.config.get("columns", [])
        mask = ~df.duplicated(subset=columns, keep=False)
        
        passing = df[mask].copy()
        failing = df[~mask].copy()
        
        if not failing.empty:
            failing["rejection_reason"] = f"Duplicate found on columns: {columns}"
        
        return passing, failing


class NonNegativeRule(QualityRule):
    """Validates that numeric columns are non-negative."""
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        columns = self.config.get("columns", [])
        
        # If no columns specified, apply to all numeric columns
        if not columns:
            columns = df.select_dtypes(include=['number']).columns.tolist()
        
        # Filter to numeric columns that exist
        numeric_cols = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]
        
        if not numeric_cols:
            return df.copy(), pd.DataFrame()
        
        mask = (df[numeric_cols] >= 0).all(axis=1)
        
        passing = df[mask].copy()
        failing = df[~mask].copy()
        
        if not failing.empty:
            failing["rejection_reason"] = f"Negative value in columns: {numeric_cols}"
        
        return passing, failing


class DateParseableRule(QualityRule):
    """Validates that date columns can be parsed."""
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        column = self.config.get("column")
        
        if column not in df.columns:
            return df.copy(), pd.DataFrame()
        
        # Try to parse dates
        parsed = pd.to_datetime(df[column], errors='coerce')
        mask = parsed.notna()
        
        passing = df[mask].copy()
        failing = df[~mask].copy()
        
        if not failing.empty:
            failing["rejection_reason"] = f"Unparseable date in column: {column}"
        
        return passing, failing


class DateFormatRule(QualityRule):
    """Validates that date columns match a specific format."""
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        column = self.config.get("column")
        date_format = self.config.get("format", "%Y-%m-%d")
        
        if column not in df.columns:
            return df.copy(), pd.DataFrame()
        
        def is_valid_format(date_str):
            try:
                datetime.strptime(str(date_str), date_format)
                return True
            except (ValueError, TypeError):
                return False
        
        mask = df[column].apply(is_valid_format)
        
        passing = df[mask].copy()
        failing = df[~mask].copy()
        
        if not failing.empty:
            failing["rejection_reason"] = f"Date format mismatch in {column} (expected: {date_format})"
        
        return passing, failing


class DateRangeRule(QualityRule):
    """Validates that dates fall within a specified range."""
    
    def validate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        column = self.config.get("column")
        min_date = pd.to_datetime(self.config.get("min_date"))
        max_date = pd.to_datetime(self.config.get("max_date"))
        
        if column not in df.columns:
            return df.copy(), pd.DataFrame()
        
        parsed = pd.to_datetime(df[column], errors='coerce')
        mask = (parsed >= min_date) & (parsed <= max_date)
        
        passing = df[mask].copy()
        failing = df[~mask].copy()
        
        if not failing.empty:
            failing["rejection_reason"] = f"Date out of range in {column} ({min_date.date()} to {max_date.date()})"
        
        return passing, failing


class RuleEngine:
    """Orchestrates quality rule validation."""
    
    RULE_CLASSES = {
        "non_null": NonNullRule,
        "no_duplicates": NoDuplicatesRule,
        "non_negative": NonNegativeRule,
        "date_parseable": DateParseableRule,
        "date_format": DateFormatRule,
        "date_range": DateRangeRule,
    }
    
    def __init__(self, config_path: str = RULES_CONFIG_PATH):
        self.config_path = config_path
        self.rules_config = self._load_config()
    
    def _load_config(self) -> Dict[str, List[Dict]]:
        """Load rules configuration from YAML."""
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def validate_table(self, table_name: str, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
        """
        Validate a table against its configured rules.
        
        Returns:
            (cleaned_df, rejected_df, validation_stats)
        """
        if table_name not in self.rules_config:
            logger.warning(f"No quality rules defined for table: {table_name}")
            return df.copy(), pd.DataFrame(), {"total_rules": 0, "passed": len(df), "failed": 0}
        
        rules_config = self.rules_config[table_name]
        current_df = df.copy()
        all_rejected = []
        
        stats = {
            "table": table_name,
            "original_count": len(df),
            "rules_applied": 0,
            "rules_details": []
        }
        
        for rule_config in rules_config:
            rule_type = rule_config.get("rule_type")
            
            if rule_type not in self.RULE_CLASSES:
                logger.warning(f"Unknown rule type: {rule_type}")
                continue
            
            rule = self.RULE_CLASSES[rule_type](rule_config)
            passing, failing = rule.validate(current_df)
            
            fail_count = len(failing)
            if fail_count > 0:
                logger.info(f"  [{table_name}] {rule_type}: {fail_count} rows failed - {rule.description}")
                all_rejected.append(failing)
                current_df = passing
            
            stats["rules_applied"] += 1
            stats["rules_details"].append({
                "rule_type": rule_type,
                "description": rule.description,
                "passed": len(passing),
                "failed": fail_count,
                "severity": rule.severity
            })
        
        # Combine all rejected rows
        rejected_df = pd.concat(all_rejected, ignore_index=True) if all_rejected else pd.DataFrame()
        
        stats["final_count"] = len(current_df)
        stats["total_rejected"] = len(rejected_df)
        
        return current_df, rejected_df, stats


def validate_all_tables(tables: Dict[str, pd.DataFrame]) -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], Dict[str, Any]]:
    """
    Validate all tables in the dataset.
    
    Returns:
        (cleaned_tables, rejected_tables, overall_stats)
    """
    engine = RuleEngine()
    cleaned = {}
    rejected = {}
    all_stats = {}
    
    for table_name, df in tables.items():
        logger.info(f"Validating {table_name}...")
        cleaned_df, rejected_df, stats = engine.validate_table(table_name, df)
        
        cleaned[table_name] = cleaned_df
        rejected[table_name] = rejected_df
        all_stats[table_name] = stats
    
    return cleaned, rejected, all_stats
