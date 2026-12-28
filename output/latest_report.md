# Bitcoin On-Chain & Decentralization Risk Report
**Generated:** 2026-12-28 14:26 UTC  
**Data Sources:** Mempool.space API, Bitnodes API

## 1. Mining Decentralization (1-Week Window)
- **Total Blocks Analyzed:** 942
- **Mining Nakamoto Coefficient (>51%):** 3 pool(s)
- **Top 2 Pools Share:** 45.97%
- **Top 3 Pools Share:** 63.38%
- **Mining Centralization Risk:** `HIGH`

| Rank | Mining Pool | Blocks (1w) | Hashrate Share |
| :--- | :--- | :--- | :--- |
| 1 | Foundry USA | 245 | 26.01% |
| 2 | AntPool | 188 | 19.96% |
| 3 | F2Pool | 164 | 17.41% |
| 4 | SpiderPool | 94 | 9.98% |
| 5 | ViaBTC | 78 | 8.28% |

## 2. Mempool & Fee Market Health
- **Unconfirmed Transactions:** 150798
- **Mempool Size:** 42.52 vMB
- **Fastest Fee:** 2 sat/vB | **Half-Hour:** 1 sat/vB | **Minimum:** 1 sat/vB
- **Congestion Risk:** `LOW`

## 3. Protocol, Nodes & Layer-2
- **Difficulty Epoch Progress:** 10.96% (Est. Change: 5.97%)
- **Reachable Full Nodes (Bitnodes):** 23160
- **Lightning Network Public Capacity:** 3753.41 BTC across 32536 channels

## 4. Risk Summary Matrix
| Risk Category | Current Signal | Risk Level | Monitoring Trigger |
| :--- | :--- | :--- | :--- |
| Mining Pool Concentration | Nakamoto = 3 | HIGH | Alert if Nakamoto <= 2 or Top 2 >= 51% |
| Mempool Congestion | 2 sat/vB / 42.52 vMB | LOW | Alert if Fastest Fee > 50 sat/vB |