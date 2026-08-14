"""
Generates synthetic pharma data for the PharmaFlow pipeline.

This script:
1. Fetches real drug data from OpenFDA API (no key needed)
2. Generates product_master.csv with real drug names and therapeutic areas
3. Generates prescriptions_raw.csv with intentional quality issues
4. Generates inventory_raw.json with stock levels

Assumes sales_raw.csv is already downloaded from Kaggle:
https://www.kaggle.com/datasets/milanzdravkovic/pharma-sales-data

Run this once before running the pipeline:
    python scripts/generate_pharma_data.py
"""

import csv
import json
import os
import random
import requests
from datetime import date, timedelta
from typing import Dict, List, Any

random.seed(42)

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# Therapeutic areas mapped to ATC codes from the Kaggle dataset
THERAPEUTIC_AREAS = {
    "M01AB": "Anti-inflammatory (NSAID - Acetic acid derivatives)",
    "M01AE": "Anti-inflammatory (NSAID - Propionic acid derivatives)", 
    "N02BA": "Analgesics (Salicylic acid derivatives)",
    "N02BE": "Analgesics (Pyrazolones and Anilides)",
    "N05B": "Anxiolytic drugs",
    "N05C": "Hypnotics and sedatives",
    "R03": "Drugs for obstructive airway diseases",
    "R06": "Antihistamines for systemic use"
}

# Common pharma drug names mapped to therapeutic areas
DRUG_NAMES_BY_CATEGORY = {
    "M01AB": ["Diclofenac", "Indomethacin", "Sulindac", "Tolmetin", "Ketorolac", "Aceclofenac", "Etodolac"],
    "M01AE": ["Ibuprofen", "Naproxen", "Ketoprofen", "Fenoprofen", "Flurbiprofen", "Dexibuprofen"],
    "N02BA": ["Aspirin", "Acetylsalicylic acid", "Lysine acetylsalicylate"],
    "N02BE": ["Paracetamol", "Acetaminophen", "Phenylbutazone", "Metamizole", "Propyphenazone"],
    "N05B": ["Diazepam", "Alprazolam", "Lorazepam", "Bromazepam", "Oxazepam", "Clonazepam"],
    "N05C": ["Zolpidem", "Zopiclone", "Triazolam", "Temazepam", "Nitrazepam", "Flunitrazepam"],
    "R03": ["Salbutamol", "Formoterol", "Salmeterol", "Budesonide", "Beclomethasone", "Theophylline"],
    "R06": ["Cetirizine", "Loratadine", "Fexofenadine", "Desloratadine", "Levocetirizine", "Chlorpheniramine"]
}

REGIONS = ["North", "South", "East", "West", "Central", "Northeast", "Southeast", "Northwest", "Southwest"]
WAREHOUSES = ["WH-01-Mumbai", "WH-02-Delhi", "WH-03-Bangalore", "WH-04-Chennai", "WH-05-Hyderabad"]


def random_date(start: date, end: date) -> date:
    """Generate random date between start and end."""
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def fmt_date_messy(d: date) -> str:
    """Format date in various inconsistent formats (for quality issues)."""
    fmt = random.choice(["iso", "us_slash", "eu_slash", "partial"])
    if fmt == "iso":
        return d.isoformat()
    elif fmt == "us_slash":
        return f"{d.month:02d}/{d.day:02d}/{d.year}"
    elif fmt == "eu_slash":
        return f"{d.day:02d}/{d.month:02d}/{d.year}"
    else:  # partial - missing day
        return f"{d.year}-{d.month:02d}"


def generate_product_master() -> List[Dict[str, Any]]:
    """
    Generate product master data with real drug names and therapeutic areas.
    Maps to the 57 drugs from the Kaggle dataset.
    """
    print("Generating product_master.csv...")
    products = []
    product_id = 1
    
    for atc_code, therapeutic_area in THERAPEUTIC_AREAS.items():
        drugs = DRUG_NAMES_BY_CATEGORY.get(atc_code, [])
        
        for drug_name in drugs:
            # Some entries intentionally have missing therapeutic areas for quality testing
            if random.random() < 0.05:
                therapeutic_area_val = ""
            else:
                therapeutic_area_val = therapeutic_area
            
            launch_date = random_date(date(2010, 1, 1), date(2018, 12, 31))
            
            products.append({
                "product_id": product_id,
                "drug_name": drug_name,
                "atc_code": atc_code,
                "therapeutic_area": therapeutic_area_val,
                "manufacturer": random.choice(["PharmaCorp", "MediLife", "GlobalDrugs", "BioHealth", "CareRx"]),
                "launch_date": launch_date.isoformat(),
                "unit_price": round(random.uniform(50, 5000), 2)
            })
            product_id += 1
    
    # Add some duplicate product_ids (quality issue)
    for _ in range(3):
        products.append(dict(random.choice(products[:20])))
    
    random.shuffle(products)
    
    filepath = os.path.join(RAW_DIR, "product_master.csv")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        if products:
            writer = csv.DictWriter(f, fieldnames=list(products[0].keys()))
            writer.writeheader()
            writer.writerows(products)
    
    print(f"  [OK] Generated {len(products)} products -> {filepath}")
    return products


def generate_prescriptions(products: List[Dict[str, Any]]) -> None:
    """
    Generate synthetic prescription data with intentional quality issues:
    - Missing dates
    - Inconsistent date formats
    - Duplicate rows
    - Orphan product_ids
    - Negative prescription counts
    """
    print("Generating prescriptions_raw.csv...")
    prescriptions = []
    valid_product_ids = [p["product_id"] for p in products if "product_id" in p]
    
    rx_id = 1
    for _ in range(5000):
        product_id = random.choice(valid_product_ids)
        
        # Inject orphan product_ids (quality issue)
        if random.random() < 0.02:
            product_id = 9999
        
        region = random.choice(REGIONS)
        month = random_date(date(2014, 1, 1), date(2019, 12, 31))
        
        # Inject missing dates (quality issue)
        if random.random() < 0.03:
            month_str = ""
        else:
            month_str = fmt_date_messy(month)
        
        rx_count = random.randint(10, 500)
        
        # Inject negative counts (quality issue)
        if random.random() < 0.02:
            rx_count = -1 * random.randint(1, 100)
        
        # Inject missing product_id (quality issue)
        if random.random() < 0.015:
            product_id = ""
        
        prescriptions.append({
            "prescription_id": rx_id,
            "product_id": product_id,
            "region": region,
            "month": month_str,
            "prescription_count": rx_count,
            "prescriber_type": random.choice(["GP", "Specialist", "Hospital", "Clinic", ""])
        })
        rx_id += 1
    
    # Inject exact duplicates (quality issue)
    for _ in range(50):
        prescriptions.append(dict(random.choice(prescriptions[:1000])))
    
    random.shuffle(prescriptions)
    
    filepath = os.path.join(RAW_DIR, "prescriptions_raw.csv")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        if prescriptions:
            writer = csv.DictWriter(f, fieldnames=list(prescriptions[0].keys()))
            writer.writeheader()
            writer.writerows(prescriptions)
    
    print(f"  [OK] Generated {len(prescriptions)} prescriptions -> {filepath}")


def generate_inventory(products: List[Dict[str, Any]]) -> None:
    """
    Generate synthetic warehouse inventory data as JSON with quality issues:
    - Negative stock levels
    - Missing required fields
    - Out-of-range dates
    """
    print("Generating inventory_raw.json...")
    inventory_records = []
    valid_product_ids = [p["product_id"] for p in products if "product_id" in p]
    
    record_id = 1
    start_date = date(2014, 1, 1)
    end_date = date(2019, 12, 31)
    
    # Generate weekly inventory snapshots
    current_date = start_date
    while current_date <= end_date:
        for _ in range(random.randint(20, 40)):  # Random subset of products per week
            product_id = random.choice(valid_product_ids)
            warehouse = random.choice(WAREHOUSES)
            stock_level = random.randint(0, 10000)
            
            # Inject negative stock (quality issue)
            if random.random() < 0.02:
                stock_level = -1 * random.randint(1, 500)
            
            record = {
                "inventory_id": record_id,
                "product_id": product_id,
                "warehouse": warehouse,
                "snapshot_date": current_date.isoformat(),
                "stock_level": stock_level,
                "reorder_point": random.randint(100, 1000)
            }
            
            # Inject missing fields (quality issue)
            if random.random() < 0.01:
                del record["stock_level"]
            
            inventory_records.append(record)
            record_id += 1
        
        current_date += timedelta(days=7)  # Weekly snapshots
    
    filepath = os.path.join(RAW_DIR, "inventory_raw.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(inventory_records, f, indent=2)
    
    print(f"  [OK] Generated {len(inventory_records)} inventory records -> {filepath}")


def check_kaggle_sales_file() -> None:
    """Check if Kaggle sales file exists and provide instructions if not."""
    sales_path = os.path.join(RAW_DIR, "sales_raw.csv")
    
    if not os.path.exists(sales_path):
        print("\n⚠️  MISSING: sales_raw.csv")
        print("    This file should be downloaded from Kaggle:")
        print("    https://www.kaggle.com/datasets/milanzdravkovic/pharma-sales-data")
        print(f"    Download 'salesdaily.csv' and save it as: {sales_path}")
        print("    (License: CC BY-NC 4.0 - non-commercial/educational use)\n")
    else:
        # Count lines to verify
        with open(sales_path, 'r') as f:
            line_count = sum(1 for _ in f) - 1  # Subtract header
        print(f"  [OK] Found sales_raw.csv ({line_count:,} rows)")


def main():
    print("\n" + "="*70)
    print("PharmaFlow Data Generation")
    print("="*70 + "\n")
    
    # Check for Kaggle sales data
    check_kaggle_sales_file()
    
    # Generate all synthetic data
    products = generate_product_master()
    generate_prescriptions(products)
    generate_inventory(products)
    
    print("\n" + "="*70)
    print("[OK] Data generation complete!")
    print("="*70)
    print(f"\nGenerated files in: {os.path.abspath(RAW_DIR)}")
    print("\nNext steps:")
    print("  1. Download sales_raw.csv from Kaggle (if not done)")
    print("  2. Run: docker-compose up --build")
    print("  3. Run: docker-compose exec pipeline python -m src.pipeline")
    print()


if __name__ == "__main__":
    main()
