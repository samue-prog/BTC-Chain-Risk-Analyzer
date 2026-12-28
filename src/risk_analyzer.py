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

    for idx, pool in enumerate(sorted_pools, start=1):
        count = pool.get("blockCount", 0)
        share = (count / total_blocks) * 100
        cumulative += share
        if nakamoto_coeff == 0 and cumulative > 51.0:
            nakamoto_coeff = idx
        if idx <= 5:
            top_list.append((pool.get("name", "Unknown"), count, round(share, 2)))

    top2_share = sum(p[2] for p in top_list[:2])
    top3_share = sum(p[2] for p in top_list[:3])

    if nakamoto_coeff <= 2 or top2_share >= 51:
        risk_level = "CRITICAL"
    elif nakamoto_coeff == 3 or top3_share >= 55:
        risk_level = "HIGH"
    else:
        risk_level = "MEDIUM"

    return {
        "total_blocks_1w": total_blocks,
        "nakamoto_coefficient": nakamoto_coeff,
        "top2_share_pct": round(top2_share, 2),
        "top3_share_pct": round(top3_share, 2),
        "top_pools": top_list,
        "mining_risk": risk_level,
    }


def generate_report() -> str:
    data = collect_bitcoin_telemetry()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    mining = compute_mining_metrics(data.get("mining_pools_1w"))
    fees = data.get("recommended_fees") or {}
    mempool = data.get("mempool") or {}
    diff = data.get("difficulty_adjustment") or {}
    ln = (data.get("lightning_stats") or {}).get("latest") or {}
    nodes = data.get("bitnodes_snapshot") or {}

    mempool_vmb = round(mempool.get("vsize", 0) / 1_000_000, 2) if mempool else "N/A"
    fastest_fee = fees.get("fastestFee", "N/A")
    ln_btc = round(ln.get("total_capacity", 0) / 1e8, 2) if ln.get("total_capacity") else "N/A"
    total_nodes = nodes.get("total_nodes", "Unavailable (Rate-limited)")

    fee_risk = (
        "HIGH" if isinstance(fastest_fee, int) and fastest_fee > 50
        else ("MEDIUM" if isinstance(fastest_fee, int) and fastest_fee > 15 else "LOW")
    )

    lines = [
        "# Bitcoin On-Chain & Decentralization Risk Report",
        f"**Generated:** {now}  ",
        "**Data Sources:** Mempool.space API, Bitnodes API\n",
        "## 1. Mining Decentralization (1-Week Window)",
    ]

    if "error" in mining:
        lines.append(f"- Status: {mining['error']}")
    else:
        lines.extend([
            f"- **Total Blocks Analyzed:** {mining['total_blocks_1w']}",
            f"- **Mining Nakamoto Coefficient (>51%):** {mining['nakamoto_coefficient']} pool(s)",
            f"- **Top 2 Pools Share:** {mining['top2_share_pct']}%",
            f"- **Top 3 Pools Share:** {mining['top3_share_pct']}%",
            f"- **Mining Centralization Risk:** `{mining['mining_risk']}`\n",
            "| Rank | Mining Pool | Blocks (1w) | Hashrate Share |",
            "| :--- | :--- | :--- | :--- |",
        ])
        for idx, (name, count, share) in enumerate(mining["top_pools"], start=1):
            lines.append(f"| {idx} | {name} | {count} | {share}% |")

    lines.extend([
        "\n## 2. Mempool & Fee Market Health",
        f"- **Unconfirmed Transactions:** {mempool.get('count', 'N/A')}",
        f"- **Mempool Size:** {mempool_vmb} vMB",
        f"- **Fastest Fee:** {fastest_fee} sat/vB | **Half-Hour:** {fees.get('halfHourFee', 'N/A')} sat/vB | **Minimum:** {fees.get('minimumFee', 'N/A')} sat/vB",
        f"- **Congestion Risk:** `{fee_risk}`\n",
        "## 3. Protocol, Nodes & Layer-2",
        f"- **Difficulty Epoch Progress:** {round(diff.get('progressPercent', 0), 2)}% (Est. Change: {round(diff.get('difficultyChange', 0), 2)}%)",
        f"- **Reachable Full Nodes (Bitnodes):** {total_nodes}",
        f"- **Lightning Network Public Capacity:** {ln_btc} BTC across {ln.get('channel_count', 'N/A')} channels\n",
        "## 4. Risk Summary Matrix",
        "| Risk Category | Current Signal | Risk Level | Monitoring Trigger |",
        "| :--- | :--- | :--- | :--- |",
        f"| Mining Pool Concentration | Nakamoto = {mining.get('nakamoto_coefficient', 'N/A')} | {mining.get('mining_risk', 'N/A')} | Alert if Nakamoto <= 2 or Top 2 >= 51% |",
        f"| Mempool Congestion | {fastest_fee} sat/vB / {mempool_vmb} vMB | {fee_risk} | Alert if Fastest Fee > 50 sat/vB |",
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