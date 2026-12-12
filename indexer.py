from dotenv import load_dotenv
load_dotenv()

import json, os
import time
from requests.exceptions import HTTPError
import pandas as pd
import geopandas as gpd
from web3 import Web3

w3 = Web3(Web3.HTTPProvider(os.environ["SEPOLIA_RPC_URL"]))
abi = json.load(open("out/ParkPassport.sol/ParkPassport.json"))["abi"]
c = w3.eth.contract(address=Web3.to_checksum_address(os.environ["PASSPORT"]), abi=abi)

os.makedirs("data", exist_ok=True)
STATE = "data/state.json"   # remembers the last block scanned
STEP = 10                   # Alchemy free tier allows only a small block range per request

def get_logs_with_retry(event, frm, to, tries=6):
    for i in range(tries):
        try:
            return event.get_logs(from_block=frm, to_block=to)
        except HTTPError as err:
            rate_limited = err.response is not None and err.response.status_code == 429
            if rate_limited and i < tries - 1:
                wait = 2 ** i  # 1, 2, 4, 8, 16 seconds
                print(f"  Rate limited, retrying in {wait}s...")
                time.sleep(wait)
                continue
            raise

def fetch(event, start, end, step=STEP):
    logs = []
    for b in range(start, end + 1, step):
        logs += get_logs_with_retry(event, b, min(b + step - 1, end))
        time.sleep(0.1)  # stay under the free plan's requests-per-second limit
    return logs

def append(new, path):
    old = pd.read_parquet(path) if os.path.exists(path) else pd.DataFrame()
    out = pd.concat([old, new], ignore_index=True)
    out.to_parquet(path, index=False)
    return out

# Extract: only blocks we haven't seen yet
start = (json.load(open(STATE))["last_block"] + 1) if os.path.exists(STATE) \
        else int(os.environ["DEPLOY_BLOCK"])
end = w3.eth.block_number
print(f"Scanning blocks {start} to {end} ({max(end - start + 1, 0)} blocks)...")

new_parks = pd.DataFrame([
    {"park_id": e.args.parkId, "name": e.args.name,
     "lat": e.args.latE6 / 1e6, "lon": e.args.lonE6 / 1e6}
    for e in fetch(c.events.ParkAdded, start, end)
])
new_stamps = pd.DataFrame([
    {"block": e.blockNumber, "tx": e.transactionHash.hex(),
     "visitor": e.args.visitor, "park_id": e.args.parkId, "token_id": e.args.tokenId}
    for e in fetch(c.events.Stamped, start, end)
])
print(f"Found {len(new_parks)} new parks and {len(new_stamps)} new stamps")

# Load: append to the saved tables, then move the high-water mark
parks = append(new_parks, "data/parks.parquet")
stamps = append(new_stamps, "data/stamps.parquet")
json.dump({"last_block": end}, open(STATE, "w"))

# Transform for the map: stamps per park
counts = (stamps.groupby("park_id").size().rename("stamps").reset_index()
          .merge(parks, on="park_id", how="right").fillna({"stamps": 0}))
gpd.GeoDataFrame(counts, geometry=gpd.points_from_xy(counts.lon, counts.lat),
                 crs="EPSG:4326").to_file("data/park_stamps.geojson")
print(counts[["park_id", "name", "stamps"]])