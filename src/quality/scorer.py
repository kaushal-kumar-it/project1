"""
Data Quality Scorer

Computes an overall quality score per pipeline run and logs it over time.
Quality score = (total_passing_rows / total_original_rows) * 100
"""

import logging
import os
import json
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)

QUALITY_LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "quality_scores.json")


def calculate_quality_score(validation_stats: Dict[str, Any]) -> float:
    """
    Calculate overall quality score from validation statistics.
    
    Returns:
        Quality score as a percentage (0-100)
    """
    total_original = 0
    total_final = 0
    
    for table_name, stats in validation_stats.items():
        total_original += stats.get("original_count", 0)
        total_final += stats.get("final_count", 0)
    
    if total_original == 0:
        return 100.0
    
    score = (total_final / total_original) * 100
    return round(score, 2)


def log_quality_score(score: float, validation_stats: Dict[str, Any]) -> None:
    """
    Log quality score to a JSON file for historical tracking.
    
    Args:
        score: Overall quality score
        validation_stats: Detailed validation statistics per table
    """
    os.makedirs(os.path.dirname(QUALITY_LOG_PATH), exist_ok=True)
    
    # Load existing log
    if os.path.exists(QUALITY_LOG_PATH):
        with open(QUALITY_LOG_PATH, 'r') as f:
            quality_log = json.load(f)
    else:
        quality_log = []
    
    # Add new entry
    entry = {
        "timestamp": datetime.now().isoformat(),
        "quality_score": score,
        "tables": {}
    }
    
    for table_name, stats in validation_stats.items():
        entry["tables"][table_name] = {
            "original_count": stats.get("original_count", 0),
            "final_count": stats.get("final_count", 0),
            "rejected_count": stats.get("total_rejected", 0),
            "rules_applied": stats.get("rules_applied", 0)
        }
    
    quality_log.append(entry)
    
    # Keep only last 100 runs
    quality_log = quality_log[-100:]
    
    # Save updated log
    with open(QUALITY_LOG_PATH, 'w') as f:
        json.dump(quality_log, f, indent=2)
    
    logger.info(f"Quality score logged: {score}%")


def get_quality_score_history(limit: int = 50) -> list:
    """
    Retrieve quality score history.
    
    Args:
        limit: Maximum number of historical records to return
    
    Returns:
        List of quality score entries
    """
    if not os.path.exists(QUALITY_LOG_PATH):
        return []
    
    with open(QUALITY_LOG_PATH, 'r') as f:
        quality_log = json.load(f)
    
    return quality_log[-limit:]
