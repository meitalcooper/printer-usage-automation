#!/usr/bin/env python3
"""
Printer Usage Data Collection Script
Queries printers via SNMP and exports data to CSV for Excel/Google Sheets
"""

import subprocess
import csv
import datetime
import sys
import logging
import os
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('printer_query.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class PrinterDataCollector:
    """Collects printer usage data via SNMP and exports to CSV"""
    
    def __init__(self):
        # Load IP addresses from environment variables
        # All IPs must be defined in .env file
        self.printers = {
            "14e150.tlv": {
                "model": "iR-ADV C356 III",
                "ip": os.getenv("PRINTER_14E150_IP")
            },
            "15s182.tlv": {
                "model": "iR-ADV C3930i",
                "ip": os.getenv("PRINTER_15S182_IP")
            },
            "16e160.tlv": {
                "model": "iR-ADV C3530 III", 
                "ip": os.getenv("PRINTER_16E160_IP")
            },
            "16n180.tlv": {
                "model": "iR-ADV C3530 III",
                "ip": os.getenv("PRINTER_16N180_IP")
            },
            "17e220.tlv": {
                "model": "iR-ADV C3530 III",
                "ip": os.getenv("PRINTER_17E220_IP")
            },
            "17n180.tlv": {
                "model": "iR-ADV C3530 III",
                "ip": os.getenv("PRINTER_17N180_IP")
            }
        }
        
        # Validate that all IP addresses are configured
        missing_ips = []
        for printer_name, printer_info in self.printers.items():
            if not printer_info["ip"]:
                missing_ips.append(printer_name)
        
        if missing_ips:
            error_msg = f"ERROR: Missing IP addresses in .env file for printers: {', '.join(missing_ips)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # OID mappings for different metrics
        self.oids = {
            "bw_large": "1.3.6.1.4.1.1602.1.11.1.3.1.4.112",    # B&W-L
            "bw_small": "1.3.6.1.4.1.1602.1.11.1.3.1.4.113",    # B&W-S
            "color_large": "1.3.6.1.4.1.1602.1.11.1.3.1.4.122", # Color-L
            "color_small": "1.3.6.1.4.1.1602.1.11.1.3.1.4.123", # Color-S
            "datetime": "1.3.6.1.2.1.25.1.2.0"                  # Date&Time
        }
        
        # Create unique filename with timestamp
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.csv_filename = f"printer_log_{timestamp}.csv"
    
    def query_snmp(self, ip: str, oid: str, community: str = "public") -> Optional[str]:
        """
        Query SNMP OID from printer
        
        Args:
            ip: Printer IP address
            oid: SNMP OID to query
            community: SNMP community string (default: public)
            
        Returns:
            SNMP response value or None if failed
        """
        try:
            cmd = [
                "snmpget", 
                "-v1", 
                "-c", community, 
                ip, 
                oid
            ]
            
            logger.info(f"Querying {ip} for OID {oid}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                # Parse the SNMP response to extract the value
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if '=' in line:
                        # Extract value after the '=' sign
                        value = line.split('=')[1].strip()
                        # Remove type prefix (e.g., "Counter32: " or "STRING: ")
                        if ':' in value:
                            value = value.split(':', 1)[1].strip()
                        logger.info(f"Successfully retrieved value: {value}")
                        return value
                logger.warning(f"Could not parse SNMP response: {result.stdout}")
                return None
            else:
                logger.error(f"SNMP query failed: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error(f"SNMP query timeout for {ip}")
            return None
        except Exception as e:
            logger.error(f"Error querying SNMP: {e}")
            return None
    
    def get_printer_data(self, printer_name: str) -> Dict:
        """
        Get all data for a specific printer
        
        Args:
            printer_name: Name of the printer
            
        Returns:
            Dictionary containing printer data
        """
        if printer_name not in self.printers:
            logger.error(f"Unknown printer: {printer_name}")
            return {}
        
        printer_info = self.printers[printer_name]
        ip = printer_info["ip"]
        model = printer_info["model"]
        
        logger.info(f"Collecting data for {printer_name} ({model}) at {ip}")
        
        # Query all metrics
        data = {
            "printer_name": printer_name,
            "model": model,
            "ip_address": ip,
            "bw_large": self.query_snmp(ip, self.oids["bw_large"]),
            "bw_small": self.query_snmp(ip, self.oids["bw_small"]),
            "color_large": self.query_snmp(ip, self.oids["color_large"]),
            "color_small": self.query_snmp(ip, self.oids["color_small"]),
            "datetime": self.query_snmp(ip, self.oids["datetime"]),
            "query_timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return data
    
    def collect_all_data(self) -> List[Dict]:
        """
        Collect data from all printers
        
        Returns:
            List of dictionaries containing printer data
        """
        all_data = []
        
        for printer_name in self.printers.keys():
            data = self.get_printer_data(printer_name)
            if data:
                all_data.append(data)
            else:
                logger.error(f"Failed to collect data for {printer_name}")
        
        return all_data
    
    def export_to_csv(self, data: List[Dict]) -> bool:
        """
        Export data to CSV file
        
        Args:
            data: List of printer data dictionaries
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(self.csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'printer_name',
                    'model', 
                    'ip_address',
                    'bw_large_total',
                    'bw_small_total',
                    'color_large_total',
                    'color_small_total',
                    'printer_datetime',
                    'query_timestamp'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()  # Always write header for new files
                
                # Write data rows
                for row in data:
                    # Convert data to CSV format
                    csv_row = {
                        'printer_name': row.get('printer_name', ''),
                        'model': row.get('model', ''),
                        'ip_address': row.get('ip_address', ''),
                        'bw_large_total': row.get('bw_large', 'N/A'),
                        'bw_small_total': row.get('bw_small', 'N/A'),
                        'color_large_total': row.get('color_large', 'N/A'),
                        'color_small_total': row.get('color_small', 'N/A'),
                        'printer_datetime': row.get('datetime', 'N/A'),
                        'query_timestamp': row.get('query_timestamp', '')
                    }
                    writer.writerow(csv_row)
            
            logger.info(f"Data exported to {self.csv_filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return False
    
    def print_summary(self, data: List[Dict]):
        """Print a summary of collected data"""
        print("\n" + "="*80)
        print("PRINTER USAGE DATA SUMMARY")
        print("="*80)
        
        for printer_data in data:
            print(f"\nPrinter: {printer_data['printer_name']}")
            print(f"Model: {printer_data['model']}")
            print(f"IP: {printer_data['ip_address']}")
            print(f"B&W Large: {printer_data.get('bw_large', 'N/A')}")
            print(f"B&W Small: {printer_data.get('bw_small', 'N/A')}")
            print(f"Color Large: {printer_data.get('color_large', 'N/A')}")
            print(f"Color Small: {printer_data.get('color_small', 'N/A')}")
            print(f"Printer DateTime: {printer_data.get('datetime', 'N/A')}")
            print(f"Query Time: {printer_data.get('query_timestamp', 'N/A')}")
            print("-" * 40)

def main():
    """Main function to run the printer data collection"""
    print("Starting Printer Data Collection...")
    print("="*50)
    
    collector = PrinterDataCollector()
    
    # Check if snmpget is available
    try:
        subprocess.run(["snmpget", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("ERROR: snmpget command not found. Please install net-snmp-utils package.")
        print("On Ubuntu/Debian: sudo apt-get install snmp snmp-mibs-downloader")
        print("On CentOS/RHEL: sudo yum install net-snmp-utils")
        sys.exit(1)
    
    # Collect data from all printers
    print("Collecting data from all printers...")
    data = collector.collect_all_data()
    
    if not data:
        print("ERROR: No data collected from any printer.")
        sys.exit(1)
    
    # Print summary
    collector.print_summary(data)
    
    # Export to CSV
    print(f"\nExporting data to {collector.csv_filename}...")
    if collector.export_to_csv(data):
        print(f"SUCCESS: Data exported to {collector.csv_filename}")
        print("You can now open this file in Excel or Google Sheets.")
    else:
        print("ERROR: Failed to export data to CSV.")
        sys.exit(1)

if __name__ == "__main__":
    main()
