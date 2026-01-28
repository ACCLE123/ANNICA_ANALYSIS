import time
import requests
import pandas as pd
from tqdm import tqdm


def get_all_closed_positions(user_address):
    base_url = "https://data-api.polymarket.com/closed-positions"
    limit = 50
    offset = 0
    all_positions = []

    pbar = tqdm(unit="positions", desc="Fetching closed positions")

    while True:
        url = (
            f"{base_url}?user={user_address}"
            f"&sortBy=realizedpnl&sortDirection=DESC"
            f"&limit={limit}&offset={offset}"
        )
        response = requests.get(url, timeout=15)
        if response.status_code != 200:
            break

        data = response.json()
        if not data:
            break

        all_positions.extend(data)
        pbar.update(len(data))
        if len(data) < limit:
            break

        offset += limit

        time.sleep(0.1)

    pbar.close()
    return all_positions


if __name__ == "__main__":
    target_address = "0x689ae12e11aa489adb3605afd8f39040ff52779e"
    positions = get_all_closed_positions(target_address)

    if positions:
        df = pd.DataFrame(positions)
        csv_filename = f"closed_positions_{target_address}.csv"
        df.to_csv(csv_filename, index=False)
        print(f"Saved closed positions to {csv_filename}")
    else:
        print("No closed positions found.")
