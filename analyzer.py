import pandas as pd

ALIASES = {
    "question": ["question", "customer_question", "query", "issue", "subject", "ticket_subject"],
    "feedback": ["agent_feedback", "feedback", "kb_feedback", "knowledge_base_feedback", "kb_helpful"],
    "handle": ["handle_time_minutes", "handle_time", "aht_minutes", "resolution_time_minutes"],
    "ticket_id": ["ticket_id", "id", "case_id"],
    "summary": ["resolution_summary", "resolution", "summary"],
    "notes": ["agent_notes", "notes", "internal_notes"],
    "result_count": ["result_count", "results_count", "search_results", "hits", "result_total"],
    "title": ["title", "article_title", "name"],
    "content": ["content", "body", "article_content", "text"],
}

def find_column(df, key):
    lower_map = {str(c).strip().lower(): c for c in df.columns}
    for candidate in ALIASES.get(key, [key]):
        if candidate in lower_map:
            return lower_map[candidate]
    return None

def validate_kb(kb):
    title = find_column(kb, "title")
    content = find_column(kb, "content")
    if title is None or content is None:
        return False, "Knowledge base CSV must include columns named 'title' and 'content' (or equivalent)."
    return True, "OK"

def prepare_problem_queries(tickets, logs, threshold):
    qcol = find_column(tickets, "question")
    if qcol is None:
        raise ValueError("Tickets CSV needs a question, customer_question, query, issue, or subject column.")

    fcol = find_column(tickets, "feedback")
    hcol = find_column(tickets, "handle")
    idcol = find_column(tickets, "ticket_id")
    scol = find_column(tickets, "summary")
    ncol = find_column(tickets, "notes")

    rows = []
    for idx, row in tickets.iterrows():
        question = str(row.get(qcol, "")).strip()
        if not question:
            continue
        feedback = str(row.get(fcol, "")).lower() if fcol else ""
        try:
            handle = float(str(row.get(hcol, "")).replace(",", "")) if hcol and str(row.get(hcol, "")).strip() else 0
        except ValueError:
            handle = 0
        unhelpful = any(word in feedback for word in ["unhelpful", "not helpful", "no", "false", "poor"])
        high_time = handle >= float(threshold)
        if unhelpful or high_time:
            rows.append({
                "source": "ticket",
                "record_id": str(row.get(idcol, f"T{idx+1}")) if idcol else f"T{idx+1}",
                "question": question,
                "handle_time_minutes": handle,
                "evidence": "Unhelpful KB feedback" if unhelpful else "High handle time",
                "resolution_summary": str(row.get(scol, "")) if scol else "",
                "agent_notes": str(row.get(ncol, "")) if ncol else "",
            })

    if logs is not None and len(logs) > 0:
        lq = find_column(logs, "question")
        rc = find_column(logs, "result_count")
        if lq:
            for idx, row in logs.iterrows():
                query = str(row.get(lq, "")).strip()
                if not query:
                    continue
                no_results = False
                if rc:
                    try:
                        no_results = float(str(row.get(rc, "")).replace(",", "")) == 0
                    except ValueError:
                        no_results = False
                if no_results:
                    rows.append({
                        "source": "query log",
                        "record_id": f"Q{idx+1}",
                        "question": query,
                        "handle_time_minutes": 0,
                        "evidence": "Zero search results",
                        "resolution_summary": "",
                        "agent_notes": "",
                    })
    result = pd.DataFrame(rows)
    if result.empty:
        return pd.DataFrame(columns=["source","record_id","question","handle_time_minutes","evidence","resolution_summary","agent_notes","cluster"])
    return result
