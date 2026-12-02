def make_article(cluster_row, clustered, kb):
    cluster_id = int(cluster_row["cluster"])
    rows = clustered[clustered["cluster"] == cluster_id]
    questions = rows["question"].astype(str).tolist()
    evidence = sorted(set(rows["evidence"].astype(str).tolist()))
    title = str(cluster_row["cluster_topic"]).strip().rstrip(".")
    article = f"""# Draft: {title}

> **Status:** Draft for knowledge manager review  
> **Detected gap:** {cluster_row['gap_status']}  
> **Frequency:** {cluster_row['frequency']} related records  
> **Closest existing article:** {cluster_row['best_article']}  
> **Similarity score:** {cluster_row['similarity']}

## Why this article is being proposed

The support analysis found recurring questions around **{title}**. Evidence included: {", ".join(evidence)}.

## Customer questions observed

"""
    for q in questions[:10]:
        article += f"- {q}\n"
    article += """
## Recommended documentation structure

1. **Overview:** Explain the feature or issue in plain language.
2. **Who this applies to:** State the affected product, account type, or customer group.
3. **Steps to resolve:** Add verified, numbered instructions from an approved product source.
4. **What to do if it still fails:** Include safe troubleshooting and escalation steps.
5. **Related topics:** Link to the closest existing knowledge base articles.

## Information still requiring verification

- Confirm the current product behaviour and exact menu names.
- Confirm eligibility, exceptions, and any applicable timelines.
- Add screenshots or links to approved internal documentation.
- Have a subject-matter expert validate all instructions before publication.

## Review note

This is an evidence-based article outline, not verified product guidance. Do not publish until the missing steps and policies have been confirmed by the documentation owner.
"""
    return article

def make_faq(cluster_row, clustered):
    rows = clustered[clustered["cluster"] == int(cluster_row["cluster"])]
    faqs = []
    for question in rows["question"].astype(str).head(8):
        faqs.append({
            "question": question,
            "answer": "Draft answer required: verify the current approved procedure and add a link to the relevant knowledge base article.",
            "review_required": "Yes"
        })
    return faqs
