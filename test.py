import time
import requests
from datetime import datetime


def get_all_activity(user_address):
    base_url = "https://data-api.polymarket.com/activity"
    limit = 100
    offset = 0
    all_activity = []

    while True:
        url = f"{base_url}?user={user_address}&limit={limit}&offset={offset}"
        response = requests.get(url, timeout=15)
        if response.status_code != 200:
            break

        data = response.json()
        if not data:
            break

        all_activity.extend(data)
        if len(data) < limit:
            break

        offset += limit
        if offset > 10000:
            break

        time.sleep(0.1)

    return all_activity


def format_timestamp(ts):
    try:
        return datetime.fromtimestamp(int(ts)).isoformat(sep=" ", timespec="seconds")
    except Exception:
        return ""


def print_activity(activity):
    for item in activity:
        ts = format_timestamp(item.get("timestamp"))
        print(
            f"{ts} | {item.get('type','')}"
            f" | side={item.get('side','')}"
            f" | price={item.get('price','')}"
            f" | size={item.get('size','')}"
            f" | usdcSize={item.get('usdcSize','')}"
            f" | title={item.get('title','')}"
            f" | outcome={item.get('outcome','')}"
            f" | tx={item.get('transactionHash','')}"
        )


if __name__ == "__main__":
    target_address = "0xdC54721bb8150D99841b67D0eBC5D42710117a4c"
    activity = get_all_activity(target_address)
    print_activity(activity)
