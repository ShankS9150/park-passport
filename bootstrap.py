from dotenv import load_dotenv
load_dotenv()

import json, os
import pandas as pd
from web3 import Web3

w3 = Web3(Web3.HTTPProvider(os.environ["SEPOLIA_RPC_URL"]))
abi = json.load(open("out/ParkPassport.sol/ParkPassport.json"))["abi"]
c = w3.eth.contract(address=Web3.to_checksum_address(os.environ["PASSPORT"]), abi=abi)
deploy = int(os.environ["DEPLOY_BLOCK"])

# 1. Parks were all added right after deployment, so a 10-block window covers them
parks = pd.DataFrame([
    {"park_id": e.args.parkId, "name": e.args.name,
     "lat": e.args.latE6 / 1e6, "lon": e.args.lonE6 / 1e6}
    for e in c.events.ParkAdded.get_logs(from_block=deploy, to_block=deploy + 9)
])
print(f"Parks found: {len(parks)}")
if len(parks) != 3:
    raise SystemExit("Expected 3 parks. Stop here and check DEPLOY_BLOCK.")
parks.to_parquet("data/parks.parquet", index=False)

# 2. Stamps: reuse what the old indexer already saved
stamps = pd.read_parquet("data/stamps.parquet")

# 3. Safety check: the contract counts every stamp it has ever minted
end = w3.eth.block_number
minted = c.functions.nextTokenId().call(block_identifier=end)
print(f"Stamps on chain: {minted}, stamps in file: {len(stamps)}")
if minted != len(stamps):
    raise SystemExit("Mismatch: some stamps are missing from the file. Don't create the state file.")

json.dump({"last_block": end}, open("data/state.json", "w"))
print(f"Bootstrap complete. Next indexer run starts at block {end + 1}.")