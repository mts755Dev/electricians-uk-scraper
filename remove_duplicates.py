"""
Remove Duplicates from CSV
Utility script to clean existing CSV files by removing duplicate entries
"""

import pandas as pd
import sys


def remove_duplicates_from_csv(input_file, output_file=None):
    """
    Remove duplicates from a CSV file based on business name, phone, and email
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to output CSV file (if None, overwrites input file)
    """
    print(f"[+] Reading CSV file: {input_file}")
    
    try:
        df = pd.read_csv(input_file)
        original_count = len(df)
        print(f"[+] Original records: {original_count}")
        
        # Remove duplicates based on business_name, phone, and email
        # Keep first occurrence
        df_unique = df.drop_duplicates(
            subset=['business_name', 'phone', 'email'],
            keep='first'
        )
        
        unique_count = len(df_unique)
        duplicates_removed = original_count - unique_count
        
        if duplicates_removed > 0:
            print(f"[+] Removed {duplicates_removed} duplicate(s)")
            print(f"[+] Unique records: {unique_count}")
        else:
            print(f"[+] No duplicates found - all records are unique")
        
        # Save to output file
        if output_file is None:
            output_file = input_file
        
        df_unique.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"[+] Saved cleaned data to: {output_file}")
        
        return unique_count, duplicates_removed
        
    except FileNotFoundError:
        print(f"[!] Error: File not found - {input_file}")
        return None, None
    except Exception as e:
        print(f"[!] Error processing file: {e}")
        import traceback
        traceback.print_exc()
        return None, None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python remove_duplicates.py <input_csv> [output_csv]")
        print("\nExamples:")
        print("  python remove_duplicates.py niceic_test.csv")
        print("  python remove_duplicates.py data.csv data_clean.csv")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    print("="*70)
    print("CSV DUPLICATE REMOVER")
    print("="*70)
    
    remove_duplicates_from_csv(input_file, output_file)
    
    print("\n[+] Done!")

