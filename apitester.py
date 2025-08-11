import requests
import argparse
import json
import csv
from datetime import datetime
from colorama import Fore, Style
from tabulate import tabulate

# Load config
with open('config.json') as f:
    config = json.load(f)

# CLI Arguments
parser = argparse.ArgumentParser(description="Simple API Testing Tool")
parser.add_argument("--endpoint", help="API endpoint to test (single test)")
parser.add_argument("--method", default="GET", choices=["GET", "POST"])
parser.add_argument("--env", default="dev", choices=["dev", "staging", "prod"])
parser.add_argument("--batch", help="Run batch tests from CSV file")
parser.add_argument("--data", help="JSON data for POST requests")
parser.add_argument("--token", help="Authorization token if required")

args = parser.parse_args()

results = []

def run_test(endpoint, method, env, token=None, data=None):
    base_url = config[env]
    url = base_url + endpoint
    headers = {}
    
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        if method.upper() == "GET":
            r = requests.get(url, headers=headers)
        else:
            payload = json.loads(data) if data else {"title": "foo", "body": "bar", "userId": 1}
            r = requests.post(url, headers=headers, json=payload)

        status = "PASS" if r.status_code == 200 else "FAIL"
        color = Fore.GREEN if status == "PASS" else Fore.RED
        print(f"{color}{status}{Style.RESET_ALL} - {method} {endpoint} [{r.status_code}]")

        results.append([
            datetime.now(),
            endpoint,
            method,
            status,
            r.status_code,
            f"{r.elapsed.total_seconds():.2f}s"
        ])

    except Exception as e:
        print(Fore.RED + f"Error: {e}" + Style.RESET_ALL)
        results.append([datetime.now(), endpoint, method, "ERROR", "-", "-"])

# Single test
if args.endpoint:
    run_test(args.endpoint, args.method, args.env, args.token, args.data)

# Batch test
if args.batch:
    with open(args.batch) as f:
        reader = csv.DictReader(f)
        for row in reader:
            run_test(row['endpoint'], row['method'], args.env, args.token, row.get('data'))

# Save CSV
with open('report.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["Timestamp", "Endpoint", "Method", "Status", "HTTP Code", "Response Time"])
    writer.writerows(results)

# Save HTML
with open('report.html', 'w') as f:
    f.write(tabulate(
        results,
        headers=["Timestamp", "Endpoint", "Method", "Status", "HTTP Code", "Response Time"],
        tablefmt="html"
    ))

print(Fore.CYAN + "\nReports generated: report.csv & report.html" + Style.RESET_ALL)
