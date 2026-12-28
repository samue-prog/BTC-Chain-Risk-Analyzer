import os
from datetime import datetime, timezone
from fetch_metrics import collect_bitcoin_telemetry


def compute_mining_metrics(pools_data: dict) -> dict:
    if not pools_data or "pools" not in pools_data:
        return {"error": "Mining pool data unavailable"}

    pools = pools_data["pools"]
    total_blocks = pools_data.get("blockCount") or sum(p.get("blockCount", 0) for p in pools)
    if total_blocks == 0:
        return {"error": "Zero blocks reported"}

    sorted_pools = sorted(pools, key=lambda x: x.get("blockCount", 0), reverse=True)
    cumulative = 0
    nakamoto_coeff = 0
    top_list = []
    total_empty = sum(p.get("emptyBlocks", 0) for p in pools)

    for idx, pool in enumerate(sorted_pools, start=1):
        count = pool.get("blockCount", 0)
        empty = pool.get("emptyBlocks", 0)
        share = (count / total_blocks) * 100
        cumulative += share
        if nakamoto_coeff == 0 and cumulative > 51.0:
            nakamoto_coeff = idx
        if idx <= 5:
            top_list.append((pool.get("name", "Unknown"), count, round(share, 2), empty))

    top2_share = sum(p[2] for p in top_list[:2])
    top3_share = sum(p[2] for p in top_list[:3])
    top5_share = sum(p[2] for p in top_list[:5])
    empty_pct = round((total_empty / total_blocks) * 100, 2)

    if nakamoto_coeff <= 2 or top2_share >= 51:
        risk_level = "CRITICAL"
    elif nakamoto_coeff == 3 or top3_share >= 55 or top5_share > 80:
        risk_level = "HIGH"
    else:
        risk_level = "MEDIUM"

    return {
        "total_blocks_1w": total_blocks,
        "nakamoto_coefficient": nakamoto_coeff,
        "top2_share_pct": round(top2_share, 2),
        "top3_share_pct": round(top3_share, 2),
        "top5_share_pct": round(top5_share, 2),
        "total_empty_blocks": total_empty,
        "empty_block_pct": empty_pct,
        "top_pools": top_list,
        "mining_risk": risk_level,
    }


def compute_fee_revenue_metrics(blocks_data: list, btc_price_usd: float) -> dict:
    if not blocks_data or not isinstance(blocks_data, list):
        return {"error": "Recent block data unavailable"}

    fee_shares = []
    fees_sats_list = []

    for blk in blocks_data:
        extras = blk.get("extras") or {}
        total_fees = extras.get("totalFees")
        reward = extras.get("reward")
        if isinstance(total_fees, (int, float)):
            fees_sats_list.append(total_fees)
            if isinstance(reward, (int, float)) and reward > 0:
                fee_shares.append((total_fees / reward) * 100)

    if not fees_sats_list:
        return {"error": "Block fee fields unavailable"}

    avg_fees_btc = (sum(fees_sats_list) / len(fees_sats_list)) / 1e8
    avg_fee_share_pct = sum(fee_shares) / len(fee_shares) if fee_shares else 0.0
    avg_fees_usd = avg_fees_btc * btc_price_usd if btc_price_usd else 0.0

    if avg_fee_share_pct < 2.0:
        budget_risk = "HIGH"
    elif avg_fee_share_pct < 5.0:
        budget_risk = "MEDIUM"
    else:
        budget_risk = "LOW"

    return {
        "blocks_sampled": len(fees_sats_list),
        "avg_fees_btc": round(avg_fees_btc, 4),
        "avg_fees_usd": round(avg_fees_usd, 2),
        "avg_fee_share_pct": round(avg_fee_share_pct, 2),
        "security_budget_risk": budget_risk,
    }


def generate_report() -> str:
    data = collect_bitcoin_telemetry()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    prices = data.get("btc_prices") or {}
    btc_usd = prices.get("USD", 0)

    mining = compute_mining_metrics(data.get("mining_pools_1w"))
    fee_rev = compute_fee_revenue_metrics(data.get("recent_blocks"), btc_usd)
    fees = data.get("recommended_fees") or {}
    mempool = data.get("mempool") or {}
    diff = data.get("difficulty_adjustment") or {}
    ln = (data.get("lightning_stats") or {}).get("latest") or {}
    nodes = data.get("bitnodes_snapshot") or {}

    mempool_vmb = round(mempool.get("vsize", 0) / 1_000_000, 2) if mempool else "N/A"
    fastest_fee = fees.get("fastestFee", "N/A")
    tx_usd_cost = (
        round(((fastest_fee * 140) / 1e8) * btc_usd, 2)
        if isinstance(fastest_fee, (int, float)) and btc_usd
        else "N/A"
    )
    ln_btc = round(ln.get("total_capacity", 0) / 1e8, 2) if ln.get("total_capacity") else "N/A"
    total_nodes = nodes.get("total_nodes", "Unavailable (Rate-limited)")

    fee_risk = (
        "HIGH" if isinstance(fastest_fee, int) and fastest_fee > 50
        else ("MEDIUM" if isinstance(fastest_fee, int) and fastest_fee > 15 else "LOW")
    )

    lines = [
        "# Bitcoin On-Chain & Decentralization Risk Report (v2)",
        f"**Generated:** {now} (System UTC)  ",
        f"**BTC Spot Price:** ${btc_usd:,} USD  " if btc_usd else "**BTC Spot Price:** N/A  ",
        "**Data Sources:** Mempool.space API, Bitnodes API\n",
        "## 1. Mining Decentralization (1-Week Window)",
    ]

    if "error" in mining:
        lines.append(f"- Status: {mining['error']}")
    else:
        top5_flag = " [EXCEEDS 80% THRESHOLD]" if mining["top5_share_pct"] > 80 else ""
        lines.extend([
            f"- **Total Blocks Analyzed:** {mining['total_blocks_1w']}",
            f"- **Mining Nakamoto Coefficient (>51%):** {mining['nakamoto_coefficient']} pool(s)",
            f"- **Top 2 Pools Share:** {mining['top2_share_pct']}% | **Top 3:** {mining['top3_share_pct']}% | **Top 5:** {mining['top5_share_pct']}%{top5_flag}",
            f"- **Empty Blocks (1w):** {mining['total_empty_blocks']} ({mining['empty_block_pct']}%)",
            f"- **Mining Centralization Risk:** `{mining['mining_risk']}`\n",
            "| Rank | Mining Pool | Blocks (1w) | Hashrate Share | Empty Blocks |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ])
        for idx, (name, count, share, empty) in enumerate(mining["top_pools"], start=1):
            lines.append(f"| {idx} | {name} | {count} | {share}% | {empty} |")

    lines.extend([
        "\n## 2. Mempool, Fees & Miner Security Budget",
        f"- **Unconfirmed Transactions:** {mempool.get('count', 'N/A')} ({mempool_vmb} vMB)",
        f"- **Recommended Fees:** Fastest `{fastest_fee}` sat/vB (~${tx_usd_cost} for 140 vB SegWit TX) | Half-Hour `{fees.get('halfHourFee', 'N/A')}` sat/vB | Min `{fees.get('minimumFee', 'N/A')}` sat/vB",
        f"- **Congestion Risk:** `{fee_risk}`",
    ])

    if "error" in fee_rev:
        lines.append(f"- **Block Fee Revenue Audit:** {fee_rev['error']}")
    else:
        lines.extend([
            f"- **Recent Blocks Sampled ({fee_rev['blocks_sampled']} blocks):** Avg `{fee_rev['avg_fees_btc']} BTC` (${fee_rev['avg_fees_usd']:,}) in fees per block",
            f"- **Fee Share of Total Block Reward:** `{fee_rev['avg_fee_share_pct']}%`",
            f"- **Fee-Revenue Compression Risk (Security Budget):** `{fee_rev['security_budget_risk']}`",
        ])

    lines.extend([
        "\n## 3. Protocol, Nodes & Layer-2",
        f"- **Difficulty Epoch Progress:** {round(diff.get('progressPercent', 0), 2)}% (Est. Change: {round(diff.get('difficultyChange', 0), 2)}%)",
        f"- **Reachable Full Nodes (Bitnodes):** {total_nodes}",
        f"- **Lightning Network Public Capacity:** {ln_btc} BTC across {ln.get('channel_count', 'N/A')} channels\n",
        "## 4. Risk Summary Matrix",
        "| Risk Category | Current Signal | Risk Level | Monitoring Trigger |",
        "| :--- | :--- | :--- | :--- |",
        f"| Mining Pool Concentration | Nakamoto = {mining.get('nakamoto_coefficient', 'N/A')}, Top 5 = {mining.get('top5_share_pct', 'N/A')}% | {mining.get('mining_risk', 'N/A')} | Alert if Top 2 >= 51% or Top 5 > 80% |",
        f"| Miner Fee Compression | Fees = {fee_rev.get('avg_fee_share_pct', 'N/A')}% of block reward | {fee_rev.get('security_budget_risk', 'N/A')} | Alert if fee share < 2% of total reward |",
        f"| Mempool Congestion | {fastest_fee} sat/vB (~${tx_usd_cost}/TX) / {mempool_vmb} vMB | {fee_risk} | Alert if Fastest Fee > 50 sat/vB |",
    ])

    return "\n".join(lines)


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    report = generate_report()
    output_path = os.path.join("output", "latest_report.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    print(f"\n[OK] Report saved to {output_path}")