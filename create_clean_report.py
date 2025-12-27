#!/usr/bin/env python3
"""
Clean Report Generator
Creates a clean Excel file with Hebrew headers and summed page counts
"""

import pandas as pd
import datetime
import os
import glob
from typing import Dict, List, Optional

class CleanReportGenerator:
    """Generates clean Excel reports from printer data"""
    
    def __init__(self):
        # Printer ID mapping
        self.printer_ids = {
            "14e150.tlv": {
                "bw_id": "04140-1-PX-2 - שחור לבן",
                "color_id": "04140-1-PX-2- צבעוני"
            },
            "15s182.tlv": {
                "bw_id": "4TB03076- שחור לבן",
                "color_id": "4TB03076- צבעוני"
            },
            "16e160.tlv": {
                "bw_id": "2GR04752 - שחור לבן", 
                "color_id": "2GR04752 - צבעוני"
            },
            "16n180.tlv": {
                "bw_id": "2GR03999 - שחור לבן",
                "color_id": "2GR03999 - צבעוני"
            },
            "17e220.tlv": {
                "bw_id": "2GR04805 - שחור לבן",
                "color_id": "2GR04805 - צבעוני"
            },
            "17n180.tlv": {
                "bw_id": "2GR04002 - שחור לבן",
                "color_id": "2GR04002 - צבעוני"
            }
        }
        
        # Column headers (Hebrew only)
        self.columns = {
            'דגם': 'Model',
            'מספר מכשיר': 'Device Number',
            'מונה נוכחי': 'Current Counter'
        }
    
    def find_latest_csv(self) -> Optional[str]:
        """Find the most recent printer_log CSV file"""
        csv_files = glob.glob("printer_log_*.csv")
        if not csv_files:
            print("No printer_log CSV files found!")
            return None
        
        # Sort by modification time and get the latest
        latest_file = max(csv_files, key=os.path.getmtime)
        print(f"Using latest file: {latest_file}")
        return latest_file
    
    def load_csv_data(self, csv_file: str) -> pd.DataFrame:
        """Load data from CSV file"""
        try:
            df = pd.read_csv(csv_file)
            print(f"Loaded {len(df)} records from {csv_file}")
            return df
        except Exception as e:
            print(f"Error loading CSV file: {e}")
            return pd.DataFrame()
    
    def create_excel_report(self, df: pd.DataFrame, filename: str = None) -> str:
        """Create Excel report with proper formatting"""
        if filename is None:
            date_str = datetime.datetime.now().strftime("%Y-%m-%d")
            filename = f"report for {date_str}.xlsx"
        
        try:
            # Create Excel writer with formatting
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Printer Report', index=False)
                
                # Get the workbook and worksheet
                workbook = writer.book
                worksheet = writer.sheets['Printer Report']
                
                # Auto-adjust column widths
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
                
                # Add borders to all cells
                from openpyxl.styles import Border, Side
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                for row in worksheet.iter_rows():
                    for cell in row:
                        cell.border = thin_border
            
            print(f"Excel report created: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error creating Excel file: {e}")
            return ""
    

def main():
    """Main function"""
    print("Clean Printer Report Generator")
    print("="*40)
    
    generator = CleanReportGenerator()
    
    # Check if specific CSV file was provided
    import sys
    csv_file = None
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
        if not os.path.exists(csv_file):
            print(f"Error: File {csv_file} not found!")
            sys.exit(1)
    
    # Generate report with Hebrew and English columns
    print("Generating report...")
    
    # Find latest CSV if not specified
    if csv_file is None:
        csv_file = generator.find_latest_csv()
        if csv_file is None:
            print("ERROR: No CSV file found")
            sys.exit(1)
    
    # Load and process data
    df = generator.load_csv_data(csv_file)
    if df.empty:
        print("ERROR: No data loaded")
        sys.exit(1)
    
    # Process data - create report with Hebrew headers only
    clean_data = []
    
    for _, row in df.iterrows():
        printer_name = row['printer_name']
        model = row['model']
        
        if printer_name not in generator.printer_ids:
            print(f"Warning: Unknown printer {printer_name}")
            continue
        
        # Get printer IDs (Hebrew version)
        bw_id = generator.printer_ids[printer_name]['bw_id']
        color_id = generator.printer_ids[printer_name]['color_id']
        
        # Calculate totals (handle N/A values)
        try:
            bw_large = int(row['bw_large_total']) if pd.notna(row['bw_large_total']) and row['bw_large_total'] != 'N/A' else 0
            bw_small = int(row['bw_small_total']) if pd.notna(row['bw_small_total']) and row['bw_small_total'] != 'N/A' else 0
            color_large = int(row['color_large_total']) if pd.notna(row['color_large_total']) and row['color_large_total'] != 'N/A' else 0
            color_small = int(row['color_small_total']) if pd.notna(row['color_small_total']) and row['color_small_total'] != 'N/A' else 0
            
            bw_total = bw_large + bw_small
            color_total = color_large + color_small
            
            # Add B&W row with Hebrew columns only
            clean_data.append({
                'דגם': model,
                'מספר מכשיר': bw_id,
                'מונה נוכחי': bw_total
            })
            
            # Add Color row with Hebrew columns only
            clean_data.append({
                'דגם': model,
                'מספר מכשיר': color_id,
                'מונה נוכחי': color_total
            })
            
            print(f"{printer_name}: B&W Total = {bw_total}, Color Total = {color_total}")
            
        except (ValueError, TypeError) as e:
            print(f"Error processing data for {printer_name}: {e}")
            continue
    
    clean_df = pd.DataFrame(clean_data)
    
    if clean_df.empty:
        print("ERROR: No data to process")
        sys.exit(1)
    
    # Create Excel report
    date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    excel_file = f"report for {date_str}.xlsx"
    excel_file = generator.create_excel_report(clean_df, excel_file)
    
    if excel_file:
        print(f"\nSUCCESS: Report created: {excel_file}")
        print("\n" + "="*60)
        print("REPORT SUMMARY")
        print("="*60)
        print(clean_df.to_string(index=False))
        print("="*60)
        print("\nReport generation completed!")
    else:
        print("ERROR: Failed to create report")
        sys.exit(1)

if __name__ == "__main__":
    main()
