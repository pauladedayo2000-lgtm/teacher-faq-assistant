"""Load policy files, split them into passages, and build a TF-IDF index."""
import re
from pathlib import Path

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

POLICY_DIR = Path(__file__).resolve().parent.parent / "data" / "policies"


def load_passages(policy_dir=POLICY_DIR):
    """Read every .md file and return one dictionary per '##' section."""
    passages = []
    for path in sorted(Path(policy_dir).glob("*.md")):
        lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
        doc_title = next((l[2:].strip() for l in lines if l.startswith("# ")), path.stem)
        current = None
        counter = 0
        for line in lines:
            if not line:
                continue
            if line.startswith("## "):
                if current:
                    passages.append(current)
                counter += 1
                current = {
                    "id": f"{path.stem}-{counter:02d}",
                    "doc_file": path.name,
                    "doc_title": doc_title,
                    "section": line[3:].strip(),
                    "tags": "",
                    "text": "",
                }
            elif line.startswith("# "):
                continue
            elif current is not None:
                if line.lower().startswith("tags:") and not current["tags"]:
                    current["tags"] = line[5:].strip()
                else:
                    current["text"] = (current["text"] + " " + line).strip()
        if current:
            passages.append(current)
    return passages


def tokenize(text):
    """Lowercase, drop common words, and treat simple plurals as one word."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    tokens = []
    for w in words:
        if w in ENGLISH_STOP_WORDS:
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        tokens.append(w)
    return tokens


def build_index(passages):
    """Turn each passage into a TF-IDF vector. Returns the vectorizer and matrix."""
    corpus = [f"{p['section']} {p['tags']} {p['text']}" for p in passages]
    vectorizer = TfidfVectorizer(
        tokenizer=tokenize,
        token_pattern=None,
        lowercase=False,
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    matrix = vectorizer.fit_transform(corpus)
    return vectorizer, matrix


if __name__ == "__main__":
    passages = load_passages()
    print(f"Loaded {len(passages)} passages from {len({p['doc_file'] for p in passages})} files\n")

    problems = [p["id"] for p in passages if not p["tags"] or not p["text"]]
    if problems:
        print("WARNING: these passages have no tags or no text:", problems, "\n")

    vectorizer, matrix = build_index(passages)
    print(f"Index shape: {matrix.shape[0]} passages x {matrix.shape[1]} terms\n")

    for p in passages[:3]:
        print(f"[{p['id']}] {p['doc_title']} > {p['section']}")
        print(f"  tags: {p['tags']}")
        print(f"  text: {p['text'][:90]}...\n")