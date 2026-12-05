"""Search the policy index and decide whether an approved answer exists."""
from sklearn.metrics.pairwise import cosine_similarity

from app.index_builder import build_index, load_passages

MIN_SCORE = 0.20
STRONG_SCORE = 0.30
MIN_SHARED_TERMS = 2
TOP_K = 3
MAX_QUESTION_LENGTH = 500
FALLBACK_MESSAGE = "No approved policy covers this. Your question has been logged for review."

SYNONYMS = {
    "time off": "leave absence",
    "vacation": "annual leave holiday",
    "holiday": "annual leave",
    "sick": "illness absence",
    "salary": "payment pay",
    "phone": "mobile device",
    "homework": "assignment marking",
    "dress": "attire clothing",
    "pupil": "student",
    "mobile": "phone",
    "hand back": "return marked",
    "corrected": "marked",
}


def expand_query(question):
    lowered = question.lower()
    extras = [value for key, value in SYNONYMS.items() if key in lowered]
    return question + " " + " ".join(extras)


class Retriever:
    def __init__(self, min_score=MIN_SCORE, top_k=TOP_K):
        self.min_score = min_score
        self.top_k = top_k
        self.passages = load_passages()
        self.vectorizer, self.matrix = build_index(self.passages)

    def search(self, question):
        question = (question or "").strip()

        if not question:
            return self._no_answer(question, 0.0, "empty", "Please type a question.")
        if len(question) > MAX_QUESTION_LENGTH:
            return self._no_answer(
                question[:MAX_QUESTION_LENGTH],
                0.0,
                "too_long",
                f"Please keep your question under {MAX_QUESTION_LENGTH} characters.",
            )

        expanded = expand_query(question)
        query_vec = self.vectorizer.transform([expanded])
        scores = cosine_similarity(query_vec, self.matrix).ravel()
        ranked = scores.argsort()[::-1][: self.top_k]
        best_score = float(scores[ranked[0]])

        if best_score < self.min_score:
            return self._no_answer(question, best_score, "below_threshold", FALLBACK_MESSAGE)

        top = self.passages[ranked[0]]
        if best_score < STRONG_SCORE and self._shared_terms(expanded, top) < MIN_SHARED_TERMS:
            return self._no_answer(question, best_score, "weak_match", FALLBACK_MESSAGE)

        results = []
        for idx in ranked:
            score = float(scores[idx])
            if score < self.min_score:
                continue
            p = self.passages[idx]
            results.append(
                {
                    "id": p["id"],
                    "doc_title": p["doc_title"],
                    "doc_file": p["doc_file"],
                    "section": p["section"],
                    "text": p["text"],
                    "score": round(score, 3),
                }
            )

        return {
            "answer_found": True,
            "question": question,
            "best_score": round(best_score, 3),
            "reason": "ok",
            "results": results,
        }

    def _shared_terms(self, text, passage):
        analyzer = self.vectorizer.build_analyzer()
        question_terms = set(analyzer(text))
        passage_terms = set(analyzer(f"{passage['section']} {passage['tags']} {passage['text']}"))
        return len(question_terms & passage_terms)

    def _no_answer(self, question, best_score, reason, message):
        return {
            "answer_found": False,
            "question": question,
            "best_score": round(best_score, 3),
            "reason": reason,
            "message": message,
            "results": [],
        }

def show(result):
    print(f"Q: {result['question']}")
    if not result["answer_found"]:
        print(f"   NO ANSWER (best score {result['best_score']}, reason: {result['reason']})")
        print(f"   {result['message']}\n")
        return
    for r in result["results"]:
        print(f"   {r['score']:.3f}  [{r['id']}] {r['doc_title']} > {r['section']}")
    print()


if __name__ == "__main__":
    import sys

    retriever = Retriever()
    questions = sys.argv[1:] or [
        "How many sick days can I take?",
        "When are lesson plans due?",
        "What should I wear on Fridays?",
        "Can I take time off to go on vacation?",
        "What time does the school bus leave?",
        "What is on the canteen menu?",
        "When do I get paid?",
        "",
    ]
    for q in questions:
        show(retriever.search(q))