#!/usr/bin/env python3
"""
Last Workday Checker
Checks if today is the last workday of the month (work week: Sunday-Thursday)
Shows desktop notification if conditions are met
"""

import datetime
import sys
import subprocess

def is_workday(date):
    """
    Check if a date is a workday (Sunday=0 through Thursday=4)
    
    Args:
        date: datetime.date object
        
    Returns:
        True if workday, False otherwise
    """
    weekday = date.weekday()  # Monday=0, Sunday=6
    # Convert to Sunday=0, Monday=1, ..., Saturday=6
    weekday_sunday_based = (weekday + 1) % 7
    # Workdays are Sunday (0) through Thursday (4)
    return weekday_sunday_based <= 4

def is_last_workday_of_month():
    """
    Check if today is the last workday of the month
    
    Returns:
        True if today is the last workday, False otherwise
    """
    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)
    
    # Check if today is a workday
    if not is_workday(today):
        return False
    
    # Check if tomorrow is either Friday or the 1st of next month
    tomorrow_weekday = tomorrow.weekday()  # Monday=0, Sunday=6
    tomorrow_weekday_sunday_based = (tomorrow_weekday + 1) % 7
    
    is_tomorrow_friday = tomorrow_weekday_sunday_based == 5
    is_tomorrow_first_of_month = tomorrow.day == 1
    
    return is_tomorrow_friday or is_tomorrow_first_of_month

def show_dialog():
    """
    Show a dialog box that requires manual dismissal
    Uses zenity on Linux for a persistent, larger notification
    """
    try:
        # Try using zenity for a dialog box (Linux)
        subprocess.run([
            'zenity',
            '--info',
            '--title=Printer Report',
            '--text=Last workday of the month: Send Printer Report',
            '--width=400',
            '--height=150',
            '--no-wrap'
        ], check=False, timeout=None)
    except FileNotFoundError:
        # Fallback to notify-send with persistent option if zenity not available
        try:
            subprocess.run([
                'notify-send',
                '--urgency=critical',
                '--expire-time=0',  # Don't expire
                'Printer Report',
                'Last workday of the month: Send Printer Report'
            ], check=False)
        except FileNotFoundError:
            # Final fallback: try plyer notification
            try:
                from plyer import notification
                notification.notify(
                    title='Printer Report',
                    message='Last workday of the month: Send Printer Report',
                    timeout=0  # Try to make it persistent (may not work on all systems)
                )
            except Exception:
                pass  # If all methods fail, silently continue

def main():
    """Main function to check and notify"""
    if is_last_workday_of_month():
        # Show dialog notification (requires manual dismissal)
        show_dialog()
        
        # Return success exit code
        sys.exit(0)
    else:
        # Exit quietly (no output)
        sys.exit(1)

if __name__ == "__main__":
    main()

