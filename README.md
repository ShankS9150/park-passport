# Texas Park Passport

An ERC-721 contract on Ethereum Sepolia that mints a "passport stamp" NFT when a wallet checks in at a Texas state park, plus an incremental Python indexer that turns on-chain events into Parquet and GeoJSON for mapping.

![Park stamps map](images/park_map2.png)

**Contract:** [View on Sepolia Etherscan](https://sepolia.etherscan.io/address/0xc44e72b3bc61da5a234aa37c2fb27cd7a224f346)

## Architecture

Solidity contract (Foundry, OpenZeppelin) → event logs on Sepolia → incremental Python indexer (web3.py) → Parquet + GeoJSON → QGIS map

- **Contract:** owner-only `addPark`, one stamp per wallet per park, `ParkAdded` and `Stamped` events with indexed topics
- **Indexer:** rebuilds state from event logs, tracks a high-water mark (last block processed) in `data/state.json`, and pages `eth_getLogs` in 10-block chunks to stay within RPC limits
- **CI:** GitHub Actions runs formatting, build and tests on every push

## What I learned

- Writing and testing smart contracts with Foundry (3 passing tests: minting, duplicate rejection, access control)
- Checks-effects-interactions: fixed a reentrancy lint by emitting events before the external `_safeMint` call
- Working around RPC block-range limits by chunking log queries
- Incremental loading: the indexer only scans new blocks, and a bootstrap script seeded its state, verified against the contract's on-chain mint counter

## Run it

```bash
# Contracts
forge install
forge test -vv

# Indexer
python3 -m venv .venv && source .venv/bin/activate
pip install web3 pandas pyarrow geopandas python-dotenv
python indexer.py
```

The indexer needs a `.env` file with `SEPOLIA_RPC_URL`, `PASSPORT` (contract address) and `DEPLOY_BLOCK`.

## Next steps

- Signed QR codes for proof of presence, verified on-chain with `ECDSA.recover`
- Non-transferable (soulbound) stamps
- Load events into Delta tables in Databricks