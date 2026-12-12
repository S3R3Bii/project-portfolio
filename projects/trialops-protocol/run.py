"""Public synthetic demonstration. No provider calls or patient records."""
import faiss
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

sections = {
    "A": "Log missing forms in the query tracker.",
    "B": "Send duplicate records to the data steward.",
    "C": "Route export requests to the study coordinator.",
}
vectorizer = TfidfVectorizer(stop_words="english", norm="l2", dtype=np.float32)
matrix = vectorizer.fit_transform(sections.values()).toarray()
index = faiss.IndexFlatIP(matrix.shape[1])
index.add(matrix)
def grounded(section, quote):
    return section in sections and bool(quote.strip()) and quote in sections[section]
def answer(question):
    query = vectorizer.transform([question]).toarray()
    scores, ids = index.search(query, 2)
    source = list(sections)[ids[0,0]]
    if scores[0,0] < .40 or scores[0,0]-scores[0,1] < .12:
        return "Refer to reviewer"
    quote = sections[source]
    if not grounded(source,quote):
        return "Refer to reviewer"
    return f"Draft [{source}] {quote}"
if __name__ == "__main__":
    assert answer("Missing forms?").startswith("Draft [A]")
    assert answer("Who handles duplicate records?").startswith("Draft [B]")
    assert answer("Which medication dose?") == "Refer to reviewer"
    assert not grounded("C",sections["A"]) and not grounded("A","")
    for q in ("Missing forms?", "Who handles duplicate records?", "Which medication dose?"):
        print(q,answer(q))
