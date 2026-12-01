# Texas Park Passport

An ERC-721 contract on Sepolia that mints a "passport stamp" NFT when a wallet checks in
at a Texas state park, plus a Python indexer that turns on-chain events into Parquet and GeoJSON.

![Park stamps map](images/park_map.png)

**Contract:** https://sepolia.etherscan.io/address/YOUR_CONTRACT_ADDRESS

## Architecture
Solidity contract (Foundry, OpenZeppelin) → event logs on Sepolia → Python indexer
(web3.py, chunked eth_getLogs) → Parquet + GeoJSON → QGIS map

## What I learned
- Writing and testing smart contracts with Foundry (3 passing tests)
- Checks-effects-interactions: fixed a reentrancy lint by emitting events before external calls
- Working around RPC block-range limits by chunking log queries (backfill pattern)

## Run it
forge test
python indexer.py   # needs SEPOLIA_RPC_URL, PASSPORT, DEPLOY_BLOCK in .env

## Next steps
- Signed QR codes for proof of presence
- Incremental indexing (track last scanned block)
- Load events into Delta tables in Databricks