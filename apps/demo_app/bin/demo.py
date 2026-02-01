#!/usr/bin/env python3
import sys
import json
import os
from datetime import datetime
import requests  # pip install requests if needed

API_URL = "http://172.20.176.1:5000/api/v2/tickets"  # Replace with your actual API

def main():
    payload = sys.stdin.read()

    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        data = {"raw": payload}

    results = data.get("results", [])

    # If no "results" but "result" exists, wrap it in a list
    if not results and "result" in data:
        results.append(data["result"])

    structured_results = []

    
    for result in results:
        priority = result.get("priority")
        priority = priority if priority is not None else "default_priority"

        state = result.get("state")
        state = state if state is not None else "default_state"

        label = result.get("label")
        label = label if label is not None else "default_label"

        assignee = result.get("assignee")
        assignee = assignee if assignee is not None else "default_assignee"


        structured_results.append({
            "priority": priority,
            "state": state,
            "label": label,
            "assignee": assignee,
        })

    alert_payload = {
        "alertTime": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "results": structured_results
    }

    # Optionally: write to local log for debugging
    script_dir = os.path.dirname(os.path.realpath(__file__))
    log_filename = os.path.join(script_dir, "alert_results.log")
    with open(log_filename, "a") as log_file:
        log_file.write("\n<-- ALERT-TRIGGERED -->\n")
        json.dump(alert_payload, log_file, indent=2)
        log_file.write("\n------------------------\n")

    # Send to API
    if structured_results:
        try:
            response = requests.post(API_URL, json=alert_payload, timeout=10)
            response.raise_for_status()

            response_data = response.json()
            ticket_id = response_data.get("ticket", {}).get("id")

            print(f"✅ Freshservice ticket created, ID={ticket_id}")

        except requests.RequestException as e:
            print(f"❌ Error sending alert to API: {e}")
            
if __name__ == "__main__":
    main()
