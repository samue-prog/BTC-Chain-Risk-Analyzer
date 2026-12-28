# Bitcoin On-Chain & Decentralization Risk Report (v2)
**Generated:** 2026-12-28 14:34 UTC (System UTC)  
**BTC Spot Price:** $48,439 USD  
**Data Sources:** Mempool.space API, Bitnodes API

## 1. Mining Decentralization (1-Week Window)
- **Total Blocks Analyzed:** 942
- **Mining Nakamoto Coefficient (>51%):** 3 pool(s)
- **Top 2 Pools Share:** 45.97% | **Top 3:** 63.38% | **Top 5:** 81.64% [EXCEEDS 80% THRESHOLD]
- **Empty Blocks (1w):** 0 (0.0%)
- **Mining Centralization Risk:** `HIGH`

| Rank | Mining Pool | Blocks (1w) | Hashrate Share | Empty Blocks |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Foundry USA | 245 | 26.01% | 0 |
| 2 | AntPool | 188 | 19.96% | 0 |
| 3 | F2Pool | 164 | 17.41% | 0 |
| 4 | SpiderPool | 94 | 9.98% | 0 |
| 5 | ViaBTC | 78 | 8.28% | 0 |

## 2. Mempool, Fees & Miner Security Budget
- **Unconfirmed Transactions:** 150274 (42.29 vMB)
- **Recommended Fees:** Fastest `1` sat/vB (~$0.07 for 140 vB SegWit TX) | Half-Hour `1` sat/vB | Min `1` sat/vB
- **Congestion Risk:** `LOW`
- **Recent Blocks Sampled (15 blocks):** Avg `0.0144 BTC` ($696.23) in fees per block
- **Fee Share of Total Block Reward:** `0.46%`
- **Fee-Revenue Compression Risk (Security Budget):** `HIGH`

## 3. Protocol, Nodes & Layer-2
- **Difficulty Epoch Progress:** 11.01% (Est. Change: 5.74%)
- **Reachable Full Nodes (Bitnodes):** 23183
- **Lightning Network Public Capacity:** 3753.41 BTC across 32536 channels

## 4. Risk Summary Matrix
| Risk Category | Current Signal | Risk Level | Monitoring Trigger |
| :--- | :--- | :--- | :--- |
| Mining Pool Concentration | Nakamoto = 3, Top 5 = 81.64% | HIGH | Alert if Top 2 >= 51% or Top 5 > 80% |
| Miner Fee Compression | Fees = 0.46% of block reward | HIGH | Alert if fee share < 2% of total reward |
| Mempool Congestion | 1 sat/vB (~$0.07/TX) / 42.29 vMB | LOW | Alert if Fastest Fee > 50 sat/vB |