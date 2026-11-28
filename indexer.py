from dotenv import load_dotenv
load_dotenv()
import json, os
import pandas as pd
import geopandas as gpd
from web3 import Web3

w3 = Web3(Web3.HTTPProvider(os.environ["SEPOLIA_RPC_URL"]))
abi = json.load(open("out/ParkPassport.sol/ParkPassport.json"))["abi"]
c = w3.eth.contract(address=Web3.to_checksum_address(os.environ["PASSPORT"]), abi=abi)
start = int(os.environ["DEPLOY_BLOCK"])

# Extract: read the event logs
end = w3.eth.block_number
STEP = 10  # Alchemy free tier allows only a small range per request

def fetch(event, start, end, step=STEP):
    logs = []
    for b in range(start, end + 1, step):
        logs += event.get_logs(from_block=b, to_block=min(b + step - 1, end))
    return logs

print(f"Scanning blocks {start} to {end}...")
park_logs = fetch(c.events.ParkAdded, start, end)
stamp_logs = fetch(c.events.Stamped, start, end)
print(f"Found {len(park_logs)} ParkAdded and {len(stamp_logs)} Stamped events")

# Transform: events -> DataFrames
parks = pd.DataFrame([
    {"park_id": e.args.parkId, "name": e.args.name,
     "lat": e.args.latE6 / 1e6, "lon": e.args.lonE6 / 1e6}
    for e in park_logs
])
stamps = pd.DataFrame([
    {"block": e.blockNumber, "tx": e.transactionHash.hex(),
     "visitor": e.args.visitor, "park_id": e.args.parkId, "token_id": e.args.tokenId}
    for e in stamp_logs
])

counts = (stamps.groupby("park_id").size().rename("stamps").reset_index()
          .merge(parks, on="park_id", how="right").fillna({"stamps": 0}))

# Load: write Parquet + GeoJSON
os.makedirs("data", exist_ok=True)
stamps.to_parquet("data/stamps.parquet")
gpd.GeoDataFrame(counts, geometry=gpd.points_from_xy(counts.lon, counts.lat),
                 crs="EPSG:4326").to_file("data/park_stamps.geojson")

print(stamps)
print(counts)