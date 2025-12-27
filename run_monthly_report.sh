#!/bin/bash
#
# Printer Report Script
# This script collects printer data and generates a report
#

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if today is the last workday of the month
# Exit quietly if conditions are not met
python3 check_last_workday.py >/dev/null 2>&1
if [ $? -ne 0 ]; then
    exit 0
fi

# Log file for monthly runs
LOG_FILE="monthly_report_$(date +%Y%m%d).log"

echo "=========================================" | tee "$LOG_FILE"
echo "Monthly Printer Report - $(date)" | tee -a "$LOG_FILE"
echo "=========================================" | tee -a "$LOG_FILE"

# Step 1: Collect printer data
echo "" | tee -a "$LOG_FILE"
echo "Step 1: Collecting printer data..." | tee -a "$LOG_FILE"
python3 printers.py 2>&1 | tee -a "$LOG_FILE"

# Step 2: Generate clean report
echo "" | tee -a "$LOG_FILE"
echo "Step 2: Generating clean report..." | tee -a "$LOG_FILE"
python3 create_clean_report.py 2>&1 | tee -a "$LOG_FILE"

echo "" | tee -a "$LOG_FILE"
echo "=========================================" | tee -a "$LOG_FILE"
echo "Report generation completed - $(date)" | tee -a "$LOG_FILE"
echo "=========================================" | tee -a "$LOG_FILE"
