import requests
import json
import time
import pandas as pd
from tqdm import tqdm

def get_all_activity(target_address, timeout_minutes=None):
    base_url = "https://data-api.polymarket.com/activity"
    all_activity = []
    limit = 100
    offset = 0

    start_time = time.time()
    timeout_seconds = None if timeout_minutes is None else timeout_minutes * 60

    print("Fetching all user activity.")
    if timeout_minutes is None:
        print("Time limit: none.")
    else:
        print(f"Time limit: {timeout_minutes} minutes.")

    pbar = tqdm(unit="records", desc="Fetching activity")

    while True:
        elapsed_time = time.time() - start_time
        if timeout_seconds is not None and elapsed_time > timeout_seconds:
            print(f"\nTime limit of {timeout_minutes} minutes reached. Stopping fetch.")
            break

        url = f"{base_url}?user={target_address}&limit={limit}&offset={offset}"

        max_retries = 3
        data_fetched = False
        for attempt in range(max_retries):
            try:
                response = requests.get(url, timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    if not data:
                        pbar.close()
                        return all_activity

                    all_activity.extend(data)
                    pbar.update(len(data))

                    if len(data) < limit:
                        pbar.close()
                        return all_activity

                    offset += limit
                    if offset > 10000:
                        print("\nReached API offset limit (10000). Stopping fetch.")
                        pbar.close()
                        return all_activity

                    data_fetched = True
                    break
                else:
                    if attempt == max_retries - 1:
                        pbar.close()
                        return all_activity
            except Exception:
                if attempt == max_retries - 1:
                    pbar.close()
                    return all_activity
                time.sleep(1)

        if not data_fetched:
            break

        time.sleep(0.1)

    pbar.close()
    return all_activity

if __name__ == "__main__":
    target_address = "0x689ae12e11aa489adb3605afd8f39040ff52779e"
    # Fetch all activity or stop after 10 minutes
    activity = get_all_activity(target_address, timeout_minutes=None)

    print(f"\nFetched {len(activity)} activity records in total.")

    if activity:
        df = pd.DataFrame(activity)

        if 'timestamp' in df.columns:
            df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
            cols = ['datetime'] + [c for c in df.columns if c != 'datetime']
            df = df[cols]

        csv_filename = f"activity_{target_address}.csv"
        df.to_csv(csv_filename, index=False)
        print(f"Saved all activity to {csv_filename}")

        json_filename = f"activity_{target_address}.json"
        with open(json_filename, "w") as f:
            json.dump(activity, f, indent=2)
        print(f"Saved all activity to {json_filename}")
    else:
        print("No activity found.")
