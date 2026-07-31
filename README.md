# Printer Meter Report Automation

A Python-based IT automation tool for collecting printer meter readings and generating a standardized monthly Excel report.

The project was developed as an in-house alternative to a third-party meter-reading service. It reduces the manual work involved in collecting page counters from multiple network printers and preparing the monthly usage report.

## Overview

The tool:

- Queries network printers over SNMP
- Collects black-and-white and color page counters
- Stores the raw results in a timestamped CSV file
- Generates an Excel report with Hebrew column headers
- Creates log files for troubleshooting
- Can be scheduled to run on the last working day of each month

The configured working week is Sunday through Thursday.

## Workflow

The automated process is managed by `run_monthly_report.sh`:

1. `check_last_workday.py` checks whether the current date is the last working day of the month.
2. A desktop notification is displayed before report generation begins.
3. `printers.py` queries the configured printers and writes the results to a CSV file.
4. `create_clean_report.py` processes the collected counters and generates the Excel report.
5. Execution details are written to a monthly log file.

The black-and-white total is calculated by combining the large- and small-page black-and-white counters. The color total is calculated in the same way.

## Requirements

- Python 3
- Linux or another environment capable of running the provided shell script
- Network access to the configured printers
- SNMP enabled on each printer
- The `snmpget` command-line tool
- `cron` for scheduled execution
- `zenity`, `notify-send`, or `plyer` for desktop notifications

Install the required Python packages:

```bash
pip3 install -r requirements.txt
```

On Ubuntu or Debian, install the SNMP tools with:

```bash
sudo apt-get install snmp
```

On Fedora or RHEL:

```bash
sudo dnf install net-snmp-utils
```

## Configuration

Printer IP addresses are loaded from a local `.env` file.

Create the file in the project directory and define the environment variables required by `printers.py`.

The `.env` file must not be committed to the repository.

Internal IP addresses, hostnames, device identifiers, SNMP credentials, and generated reports should also remain outside version control.

## Usage

### Run the scheduled monthly process

```bash
./run_monthly_report.sh
```

If the current date is not the last working day of the month, the script exits without collecting data or generating a report.

If the date check succeeds, the script displays a notification and starts the complete reporting process.

### Collect printer data manually

```bash
python3 printers.py
```

This command queries the configured printers and creates a timestamped CSV file.

### Generate a report manually

Generate a report from the most recently modified printer CSV file:

```bash
python3 create_clean_report.py
```

Generate a report from a specific CSV file:

```bash
python3 create_clean_report.py printer_log_YYYYMMDD_HHMMSS.csv
```

## Generated Files

### Raw data

```text
printer_log_YYYYMMDD_HHMMSS.csv
```

Contains the raw printer counters and query information.

### SNMP log

```text
printer_query.log
```

Contains SNMP query results, errors, and connection information.

### Monthly execution log

```text
monthly_report_YYYYMMDD.log
```

Contains the output from the scheduled collection and report-generation process.

### Excel report

```text
report for YYYY-MM-DD.xlsx
```

The report contains the following columns:

| Column | Description |
| --- | --- |
| דגם | Printer model |
| מספר מכשיר | Device identifier and counter type |
| מונה נוכחי | Current page count |

Each printer has separate rows for black-and-white and color counters.

## Scheduling

Open the current user's crontab:

```bash
crontab -e
```

Add an entry such as:

```text
0 11 * * * /path/to/printer-meter-report/run_monthly_report.sh
```

Replace `/path/to/printer-meter-report` with the local path to the project.

The cron job runs every day at 11:00. The date-checking script determines whether the reporting process should continue.

## Project Structure

```text
.
|-- check_last_workday.py
|-- printers.py
|-- create_clean_report.py
|-- run_monthly_report.sh
|-- requirements.txt
`-- README.md
```

- `check_last_workday.py` checks the date and displays the notification.
- `printers.py` collects printer counters over SNMP and exports them to CSV.
- `create_clean_report.py` processes the collected data and creates the Excel report.
- `run_monthly_report.sh` runs the complete monthly workflow.
- `requirements.txt` lists the required Python packages.

## Data Protection

This project processes information from internal network devices.

Before publishing or sharing the project:

- Replace internal printer names with generic identifiers
- Remove internal device and asset numbers
- Do not include real IP addresses
- Do not commit `.env` files
- Do not commit generated CSV, Excel, or log files
- Review the Git history for previously committed internal information

## Troubleshooting

### `snmpget` is not available

Install the appropriate SNMP package for the operating system and confirm that the following command works:

```bash
snmpget --version
```

### A printer cannot be reached

- Confirm that its IP address is configured
- Verify that the device is reachable from the current network
- Confirm that SNMP is enabled
- Check network and firewall restrictions
- Review `printer_query.log`

### No CSV file was created

- Run `printers.py` directly
- Review its terminal output
- Confirm that all dependencies are installed
- Check `printer_query.log`

### The Excel report was not created

- Confirm that a valid `printer_log_*.csv` file exists
- Run `create_clean_report.py` directly
- Review the terminal output for missing columns or invalid counter values
