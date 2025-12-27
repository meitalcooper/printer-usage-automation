# Printer Usage Data Collection & Report System

Automated system for collecting printer usage data and generating Excel reports.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Run the report:**
   ```bash
   ./run_monthly_report.sh
   ```

   The script will automatically check if today is the last workday of the month (work week: Sunday-Thursday). If conditions are met, it will show a desktop notification and proceed with the report. Otherwise, it exits quietly.

   Or run individual steps manually:
   ```bash
   python3 printers.py              # Collect printer data
   python3 create_clean_report.py  # Generate report
   ```

## How It Works

### Automatic Monthly Execution

The script is designed to run automatically on the last workday of each month. When run via cron:

1. **Date Check**: Verifies if today is the last workday of the month (work week: Sunday-Thursday)
   - Today must be a workday (Sunday through Thursday)
   - Tomorrow must be either Friday or the 1st of the next month
2. **Notification**: If conditions are met, shows desktop notification: "Last workday of the month: Send Printer Report"
3. **Report Generation**: Proceeds with data collection and report generation
4. **Quiet Exit**: If conditions are not met, exits silently without generating output

### Manual Execution

When you run the script manually, it will:
1. Check if today is the last workday (same logic as above)
2. If conditions are met: show notification and proceed
3. If conditions are not met: exit quietly
4. Collect data from all 6 printers via SNMP
5. Generate a single Excel report with Hebrew columns only:
   - דגם (Model)
   - מספר מכשיר (Device Number)
   - מונה נוכחי (Current Counter)
6. Save the report as `report for YYYY-MM-DD.xlsx` (date format)

## Report Format

The report includes only Hebrew columns:
- **דגם**: Printer model
- **מספר מכשיר**: Device identifier (B&W and Color entries for each printer)
- **מונה נוכחי**: Total page count (B&W and Color)

## Files Generated

### Data Files:
- `printer_log_YYYYMMDD_HHMMSS.csv` - Raw printer data
- `printer_query.log` - Detailed SNMP logs

### Reports:
- `report for YYYY-MM-DD.xlsx` - Excel report with Hebrew columns only

## Printer Configuration

Printer IP addresses are configured in the `.env` file. Copy `.env.example` to `.env` and fill in your actual IP addresses.

| Printer | Model | Environment Variable |
|---------|-------|---------------------|
| 14e150.tlv | iR-ADV C356 III | `PRINTER_14E150_IP` |
| 15s182.tlv | iR-ADV C3930i | `PRINTER_15S182_IP` |
| 16e160.tlv | iR-ADV C3530 III | `PRINTER_16E160_IP` |
| 16n180.tlv | iR-ADV C3530 III | `PRINTER_16N180_IP` |
| 17e220.tlv | iR-ADV C3530 III | `PRINTER_17E220_IP` |
| 17n180.tlv | iR-ADV C3530 III | `PRINTER_17N180_IP` |

**Important:** The `.env` file must be configured before running the script. See `.env.example` for the template.

## Troubleshooting

### Can't connect to printers?
- Verify your `.env` file is configured with correct IP addresses
- Check network connectivity to your printer IPs
- Verify SNMP is enabled on printers
- Check firewall settings

### Report not generating?
- Check that CSV file was created: `ls printer_log_*.csv`
- Verify all printers are accessible
- Check log files for errors

## Automation

To set up automatic monthly reports, add this to your crontab:

```bash
crontab -e
```

Add this line to run daily at 11:00 AM:

```
0 11 * * * /home/mecooper/printers-tlv-script/run_monthly_report.sh
```

**Important:** Replace `/home/mecooper/printers-tlv-script` with the actual path where the script is located.

The script will automatically detect the last workday of each month and generate the report only on that day.

## Support

For questions, check the log files in the directory.
