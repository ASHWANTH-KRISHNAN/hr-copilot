"""HR Copilot: ask questions about a folder of .txt documents, fully offline.

Usage:
    python hr_copilot.py path/to/folder
    python hr_copilot.py path/to/folder --model llama3.2:latest
"""
import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

import ollama

DOCS_FOLDER = r"C:\Users\Ashwanthkrishnan\Downloads\Infinite_Technologies_HR_Knowledge_Base\hr_copilot\Infinite_Technologies_HR_Knowledge_Base"  # <-- paste your folder path here
CHAT_MODEL = "qwen3.5:4b"
EMBED_MODEL = "nomic-embed-text"  # optional, improves search
CHUNK_SIZE = 1000                 # characters per chunk
TOP_K = 5                         # chunks sent to the model

STOPWORDS = set("a an the is are was were be to of in on for and or if i my me we our you your "
                "do does can how what when where which who will with it this that am as at by".split())

SYSTEM_PROMPT = """You are an HR assistant. Answer using ONLY the context below.
Rules:
- If the answer is not in the context, reply: "I could not find this in the HR documents."
- Never guess numbers, dates or policies.
- Keep the answer short and clear.
- End with the source file name(s) you used."""


def split_text(text):
    """Group paragraphs into chunks of about CHUNK_SIZE characters."""
    chunks, current = [], ""
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if current and len(current) + len(para) > CHUNK_SIZE:
            chunks.append(current)
            current = ""
        # Cut very long paragraphs, with a small overlap
        while len(para) > CHUNK_SIZE:
            chunks.append(para[:CHUNK_SIZE])
            para = para[CHUNK_SIZE - 150:]
        current = f"{current}\n\n{para}".strip()
    if current:
        chunks.append(current)
    return chunks


def load_documents(folder):
    chunks = []
    for path in sorted(Path(folder).rglob("*.txt")):
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            text = path.read_text(encoding="cp1252", errors="replace")
        chunks += [{"source": path.name, "text": c} for c in split_text(text)]
    return chunks


def tokenize(text):
    words = re.findall(r"\w+", text.lower())
    # Drop a trailing "s" so "leaves" matches "leave"
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in STOPWORDS]


def keyword_rank(query, chunks):
    """BM25 keyword search. Returns chunk indexes, best first."""
    docs = [Counter(tokenize(c["source"] + " " + c["text"])) for c in chunks]
    avg_len = sum(sum(d.values()) for d in docs) / len(docs) or 1
    scores = [0.0] * len(docs)
    for term in set(tokenize(query)):
        df = sum(term in d for d in docs)
        idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, d in enumerate(docs):
            tf = d[term]
            if tf:
                norm = 1.5 * (0.25 + 0.75 * sum(d.values()) / avg_len)
                scores[i] += idf * tf * 2.5 / (tf + norm)
    ranked = sorted(range(len(docs)), key=lambda i: scores[i], reverse=True)
    return [i for i in ranked if scores[i] > 0]


def embed(texts):
    vectors = []
    for i in range(0, len(texts), 32):
        vectors += ollama.embed(model=EMBED_MODEL, input=texts[i:i + 32])["embeddings"]
    return vectors


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1)


def search(query, chunks, vectors):
    rankings = [keyword_rank(query, chunks)]
    if vectors:
        q = embed(["search_query: " + query])[0]
        rankings.append(sorted(range(len(chunks)), key=lambda i: cosine(q, vectors[i]), reverse=True))
    # Merge keyword and meaning-based results (reciprocal rank fusion)
    scores = Counter()
    for ranking in rankings:
        for position, i in enumerate(ranking):
            scores[i] += 1 / (60 + position)
    return [chunks[i] for i, _ in scores.most_common(TOP_K)]


def answer(query, hits, model):
    context = "\n\n".join(f"[Source: {h['source']}]\n{h['text']}" for h in hits)
    stream = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"},
        ],
        stream=True,
        think=False,  # faster replies from qwen
        options={"temperature": 0.1, "num_ctx": 8192},
    )
    for part in stream:
        print(part["message"]["content"], end="", flush=True)
    print()


def main():
    parser = argparse.ArgumentParser(description="HR Copilot")
    parser.add_argument("folder", nargs="?", default=DOCS_FOLDER, help="folder containing .txt documents")
    parser.add_argument("--model", default=CHAT_MODEL, help="Ollama chat model")
    args = parser.parse_args()

    if not Path(args.folder).is_dir():
        sys.exit(f"Folder not found: {args.folder}")
    chunks = load_documents(args.folder)
    if not chunks:
        sys.exit("No text found in any .txt file in that folder.")
    print(f"Loaded {len({c['source'] for c in chunks})} file name(s), {len(chunks)} chunks.")

    vectors = None
    try:
        print("Indexing documents...")
        vectors = embed(["search_document: " + c["text"] for c in chunks])
    except ConnectionError:
        sys.exit("Cannot reach Ollama. Start the Ollama app or run: ollama serve")
    except ollama.ResponseError as e:
        print(f"Embedding model unavailable ({e}). Using keyword search only.")
        print(f"For better results run: ollama pull {EMBED_MODEL}")

    print(f"\nHR Copilot ready ({args.model}). Type 'exit' to quit.")
    while True:
        try:
            query = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() in {"exit", "quit"}:
            break
        if not query:
            continue
        try:
            hits = search(query, chunks, vectors)
            if not hits:
                print("Copilot: I could not find this in the HR documents.")
                continue
            print("Copilot: ", end="", flush=True)
            answer(query, hits, args.model)
        except (ConnectionError, ollama.ResponseError) as e:
            print(f"\nOllama error: {e}")


if __name__ == "__main__":
    main()
