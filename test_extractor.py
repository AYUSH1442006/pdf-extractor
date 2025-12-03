"""
Test script for PDF to Excel Extractor
Validates output quality and completeness
"""

import pandas as pd
import sys
from pathlib import Path


def validate_excel_output(excel_path: str) -> dict:
    """
    Validate the generated Excel file.
    
    Args:
        excel_path: Path to Excel file to validate
        
    Returns:
        Dictionary with validation results
    """
    results = {
        "file_exists": False,
        "has_data": False,
        "has_required_columns": False,
        "row_count": 0,
        "empty_keys": 0,
        "empty_values": 0,
        "empty_comments": 0,
        "issues": []
    }
    
    # Check file exists
    excel_file = Path(excel_path)
    if not excel_file.exists():
        results["issues"].append(f"File not found: {excel_path}")
        return results
    
    results["file_exists"] = True
    
    try:
        # Read Excel
        df = pd.read_excel(excel_path)
        
        # Check if has data
        if len(df) == 0:
            results["issues"].append("Excel file is empty (no rows)")
            return results
        
        results["has_data"] = True
        results["row_count"] = len(df)
        
        # Check required columns
        required_columns = ["Key", "Value", "Comments"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            results["issues"].append(f"Missing columns: {', '.join(missing_columns)}")
            return results
        
        results["has_required_columns"] = True
        
        # Count empty cells
        results["empty_keys"] = df["Key"].isna().sum() + (df["Key"] == "").sum()
        results["empty_values"] = df["Value"].isna().sum() + (df["Value"] == "").sum()
        results["empty_comments"] = df["Comments"].isna().sum() + (df["Comments"] == "").sum()
        
        # Warnings for empty cells
        if results["empty_keys"] > 0:
            results["issues"].append(f"Warning: {results['empty_keys']} empty keys found")
        
        if results["empty_values"] > 0:
            results["issues"].append(f"Warning: {results['empty_values']} empty values found")
        
        # Check data quality
        if len(df) < 10:
            results["issues"].append(f"Warning: Only {len(df)} rows extracted - seems too few")
        
        # Check for duplicate keys
        duplicate_keys = df[df.duplicated(subset=["Key"], keep=False)]
        if not duplicate_keys.empty:
            results["issues"].append(f"Info: {len(duplicate_keys)} duplicate keys (may be intentional)")
        
    except Exception as e:
        results["issues"].append(f"Error reading Excel: {str(e)}")
        return results
    
    return results


def print_validation_report(results: dict):
    """Print formatted validation report."""
    print("\n" + "=" * 70)
    print("VALIDATION REPORT")
    print("=" * 70)
    print()
    
    # Status checks
    print("📋 File Checks:")
    print(f"   {'✅' if results['file_exists'] else '❌'} File exists")
    print(f"   {'✅' if results['has_data'] else '❌'} Has data")
    print(f"   {'✅' if results['has_required_columns'] else '❌'} Has required columns (Key, Value, Comments)")
    print()
    
    # Statistics
    if results["has_data"]:
        print("📊 Statistics:")
        print(f"   Total rows: {results['row_count']}")
        print(f"   Empty keys: {results['empty_keys']}")
        print(f"   Empty values: {results['empty_values']}")
        print(f"   Empty comments: {results['empty_comments']}")
        print()
    
    # Issues
    if results["issues"]:
        print("⚠️  Issues Found:")
        for issue in results["issues"]:
            print(f"   • {issue}")
        print()
    else:
        print("✅ No issues found!")
        print()
    
    # Overall status
    if results["has_data"] and results["has_required_columns"] and results["row_count"] >= 10:
        print("🎉 VALIDATION PASSED")
    else:
        print("❌ VALIDATION FAILED")
    
    print("=" * 70)
    print()


def preview_data(excel_path: str, num_rows: int = 10):
    """Show preview of extracted data."""
    try:
        df = pd.read_excel(excel_path)
        
        print("\n" + "=" * 70)
        print(f"DATA PREVIEW (First {num_rows} rows)")
        print("=" * 70)
        print()
        
        # Set display options
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.max_colwidth', 50)
        
        print(df.head(num_rows).to_string(index=False))
        print()
        print(f"... and {len(df) - num_rows} more rows")
        print("=" * 70)
        print()
        
    except Exception as e:
        print(f"❌ Error previewing data: {str(e)}")


def main():
    """Main test function."""
    if len(sys.argv) < 2:
        print("Usage: python test_extractor.py <output.xlsx>")
        print("\nExample:")
        print("  python test_extractor.py output.xlsx")
        sys.exit(1)
    
    excel_file = sys.argv[1]
    
    print("=" * 70)
    print("PDF to Excel Extractor - Test Suite")
    print("=" * 70)
    print(f"\nTesting file: {excel_file}\n")
    
    # Run validation
    results = validate_excel_output(excel_file)
    print_validation_report(results)
    
    # Show preview if valid
    if results["has_data"] and results["has_required_columns"]:
        preview_data(excel_file)
    
    # Exit code
    if results["has_data"] and results["has_required_columns"]:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()