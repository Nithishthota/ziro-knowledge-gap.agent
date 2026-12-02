def make_gap_report(gaps):
    return gaps.to_csv(index=False).encode("utf-8")

def make_markdown_report(gaps, total):
    lines = [
        "# Knowledge Base Gap Summary",
        "",
        f"- Problem questions analyzed: **{total}**",
        f"- Clusters identified: **{len(gaps)}**",
        "",
        "| Topic | Frequency | Gap status | Closest article | Similarity |",
        "|---|---:|---|---|---:|",
    ]
    for _, row in gaps.iterrows():
        lines.append(f"| {row['cluster_topic']} | {row['frequency']} | {row['gap_status']} | {row['best_article']} | {row['similarity']} |")
    lines += [
        "",
        "## Interpretation",
        "",
        "Similarity scores are automated indicators, not proof of coverage. A knowledge manager must review the source article and verify whether it fully answers the customer question.",
    ]
    return "\n".join(lines)
