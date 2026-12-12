# TrialOps AI Copilot

**Keep approval with a human.** The full app’s rule baseline missed seven required escalations on a 60-ticket synthetic evaluation.

![Rule baseline caught 16 of 23 required handoffs](review.svg)

[Open the Streamlit app](https://trialops-jjean.streamlit.app/) · [Evaluation context](https://james-jean-data-science.s3r3bii.chatgpt.site/#trialops)

## Reproduce the retrieval step

Run `python -m pip install -r requirements.txt` and `python run.py` here. The standalone example indexes fictional protocol clauses with TF-IDF and FAISS. It prints extractive drafts with exact citations and refers uncertain queries to a reviewer. Tests include a missing source and an incorrect citation. The thresholds are illustrative.

The full RAG app adds review history, ticket triage and optional Gemini integration. The public example exercises retrieval and citation checks independently. It does not reproduce the app's ticket benchmark or call any external model.
