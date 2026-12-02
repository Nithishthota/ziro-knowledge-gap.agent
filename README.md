# Ziro Digital — Knowledge Base Gap Detector Agent

A free, beginner-friendly Streamlit application that analyzes resolved support tickets and internal knowledge-base search logs, groups recurring questions, checks existing documentation, and drafts review-ready Markdown article outlines.

## Features

- Upload support ticket, KB article, and query-log CSV files.
- Detect tickets marked unhelpful and tickets above a configurable handle-time threshold.
- Include internal searches that returned zero results.
- Group related questions using lightweight TF-IDF + KMeans.
- Optionally use Sentence Transformers (`all-MiniLM-L6-v2`) for deeper semantic similarity.
- Compare question clusters with existing KB articles.
- Label topics as `Missing`, `Possibly incomplete`, or `Likely covered`.
- Generate Markdown article outlines, FAQ CSV, and gap reports.

## Run locally

Python 3.10+ is recommended.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown in the terminal.

## Optional semantic mode

The default TF-IDF mode is lightweight and does not need an API key. To enable the optional Sentence Transformers mode:

```bash
pip install -r optional-requirements.txt
```

Then select **Use Sentence Transformers** in the app sidebar. The first run downloads the model and may take several minutes. On free hosting, memory and startup limits may apply.

## CSV formats

### Tickets CSV

Required: a question column (`question`, `customer_question`, `query`, `issue`, or `subject`).

Recognized optional columns:
- `ticket_id`
- `agent_feedback` (e.g. `Unhelpful` or `Helpful`)
- `handle_time_minutes`
- `resolution_summary`
- `agent_notes`

A ticket is selected if feedback contains an unhelpful indicator or handle time is at/above the chosen threshold.

### KB articles CSV

Required columns: `title` and `content`.

### Query logs CSV

Required to use zero-result logs: `query` and `result_count`. Rows with `result_count` equal to zero are added to the analysis.

Sample CSV files are in `data/`.

## Deploy free with Streamlit Community Cloud

1. Create a GitHub account and a **public** repository.
2. Upload all files and folders in this project, preserving the folder structure.
3. Visit https://share.streamlit.io/ and sign in with GitHub.
4. Choose **Create app**, select your repository, branch, and `app.py`.
5. Deploy. The first deployment can take a few minutes.
6. Open the generated app URL on your phone.

Free hosting availability, resource limits, and sleep behaviour are controlled by Streamlit and may change. The lightweight TF-IDF mode is recommended for free hosting.

## Important limitations and responsible use

- Use synthetic or anonymized data. Do not upload names, phone numbers, email addresses, payment details, passwords, or other personal/customer-sensitive information.
- Similarity scores are signals, not proof that a document answers a question.
- The generated articles and FAQ answers are intentionally marked for review. The app does not know your company's actual product policies and must not invent them.
- A knowledge manager or subject-matter expert must verify instructions before publication.
- This is a decision-support prototype, not an autonomous publishing system.

## Safe failure test

Upload a ticket with an unclear question such as "It is not working" and a very short note. Confirm that the generated draft asks for verification and does not invent a troubleshooting procedure.
