from flask import Flask, jsonify
import requests
import os
import schedule
import time
import threading
from datetime import datetime, timedelta

# --- CONFIGURATION ---
PUSHOVER_USER_KEY = os.environ.get("PUSHOVER_USER_KEY", "u74zhce9croi84p6k7gsn346bhoz7a")
PUSHOVER_API_TOKEN = os.environ.get("PUSHOVER_API_TOKEN", "ayw8te68ox3kdtrfwfgk6bjr1msegg")
UPRN = os.environ.get("UPRN", "100121309669")

BIN_API_URL = f"https://forms.southandvale.gov.uk/api/property/bins/{UPRN}"
PUSHOVER_URL = "https://api.pushover.net/1/messages.json"

app = Flask(__name__)

def parse_bin_data(data):
    """
    Parses the BinDay API response to find upcoming bins.
    """
    due_bins = []

    # Navigate the complex API structure: setData -> week -> day -> bins
    set_data = data.get('setData', {})
    weeks = set_data.get('week', [])

    if not isinstance(weeks, list):
        return []

    for week in weeks:
        days = week.get('day', [])
        if not isinstance(days, list):
            continue

        for day in days:
            date_str = day.get('collection_date', '')
            bins = day.get('bins', [])

            if not isinstance(bins, list):
                continue

            for bin_item in bins:
                bin_type = bin_item.get('bin_type') or bin_item.get('name', 'Unknown Bin')
                due_bins.append({
                    'date': date_str,
                    'type': bin_type
                })

    return due_bins

def send_pushover_notification(message):
    payload = {
        "token": PUSHOVER_API_TOKEN,
        "user": PUSHOVER_USER_KEY,
        "message": message,
        "title": "🗑️ Bin Day Reminder",
        "priority": 1
    }
    try:
        r = requests.post(PUSHOVER_URL, data=payload, timeout=10)
        r.raise_for_status()
        print(f"Pushover notification sent: {message}")
    except Exception as e:
        print(f"Failed to send Pushover notification: {e}")

def check_bins_and_notify():
    print(f"Checking bins for UPRN {UPRN}...")
    try:
        response = requests.get(BIN_API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%d/%m/%Y')

        all_upcoming = parse_bin_data(data)
        due_tomorrow = [b['type'] for b in all_upcoming if b['date'] == tomorrow]

        if due_tomorrow:
            bin_list = ", ".join(due_tomorrow)
            message = f"Tomorrow is {bin_list} collection day! Please put them out. 🗑️"
            send_pushover_notification(message)
        else:
            print("No bins due tomorrow.")

    except Exception as e:
        print(f"Error checking bins: {e}")

# Scheduler setup
def run_scheduler():
    schedule.every().day.at("18:00").do(check_bins_and_notify)
    print("Scheduler started. Checking daily at 18:00...")
    while True:
        schedule.run_pending()
        time.sleep(60)

@app.route('/test-notify')
def test_notify():
    send_pushover_notification("Test message from your Bin Reminder server! 🔔")
    return jsonify({"status": "Test notification sent!"})

@app.route('/check-now')
def check_now():
    check_bins_and_notify()
    return jsonify({"status": "Check completed. Check your phone for notifications!"})

@app.route('/what-is-next')
def what_is_next():
    try:
        response = requests.get(BIN_API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        all_bins = parse_bin_data(data)
        if not all_bins:
            return jsonify({"error": "No upcoming bins found"}), 404

        # Filter for bins that are today or in the future
        today = datetime.now().date()
        future_bins = []
        for b in all_bins:
            try:
                # API date format is dd/mm/yyyy
                bin_date = datetime.strptime(b['date'], '%d/%m/%Y').date()
                if bin_date >= today:
                    future_bins.append({'date_obj': bin_date, 'original': b})
            except (ValueError, TypeError):
                continue

        if not future_bins:
            return jsonify({"error": "No future bin collections found in the API data"}), 404

        # Sort by date to make sure we get the absolute next one
        future_bins.sort(key=lambda x: x['date_obj'])
        next_bin = future_bins[0]['original']

        message = f"Your next bin collection is {next_bin['type']} on {next_bin['date']}."

        send_pushover_notification(message)
        return jsonify({"status": "Notification sent!", "message": message})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    threading.Thread(target=run_scheduler, daemon=True).start()
    app.run(host='0.0.0.0', port=5001)
