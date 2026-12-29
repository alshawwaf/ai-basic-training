# Demo Kit — Security Analyst Assistant
#
# A customer-facing RAG demo that loads all .md files from the corpus.
#
# Setup:
#   pip install sentence-transformers numpy
#   Set ONE of these in the terminal in which you start it:
#     ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY,
#     or OLLAMA_MODEL (a local model, e.g. huihui_ai/qwen3.5-abliterated:2B)
#     PowerShell:      $env:ANTHROPIC_API_KEY="your-key-here"
#     Command Prompt:  set ANTHROPIC_API_KEY=your-key-here
#     Mac/Linux:       export ANTHROPIC_API_KEY="your-key-here"
#
# Run:
#   python demo_assistant.py              (scripted demo — 4 pre-built queries)
#   python demo_assistant.py --interactive (open Q&A with the audience)

import os
import re
import sys
import glob
import numpy as np
from typing import List, Dict
from pathlib import Path

# llm_client.py and the documents are in curriculum/stage4_genai
STAGE4_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "curriculum", "stage4_genai")
sys.path.insert(0, STAGE4_DIR)
from llm_client import get_client

DATA_DIR = os.path.join(STAGE4_DIR, "data")


# ── Document Loader ──────────────────────────────────────────────────────────
def load_corpus(data_dir: str) -> Dict[str, str]:
    """Load all .md files from the data directory into a dict of {name: content}."""
    docs = {}
    for filepath in sorted(glob.glob(os.path.join(data_dir, "*.md"))):
        if Path(filepath).name == "README.md":  # it describes the folder and is not a source
            continue
        name = Path(filepath).stem.replace("_", " ").title()
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        if content.strip():
            docs[name] = content
    return docs


# ── RAG Engine ───────────────────────────────────────────────────────────────
class RAGEngine:
    """Searches in small parts, but hands over whole documents.

    A small part is easy to match with a question. The answer often needs the rest of the document
    too, for example a table further down, so the model gets the documents of the best parts.
    """

    def __init__(self, docs: Dict[str, str], chunk_size: int = 120, max_words: int = 1500):
        self.docs = docs
        self.max_words = max_words  # of a longer document, only the best parts are handed over
        self.chunks: List[str] = []
        self.sources: List[str] = []
        for name, text in docs.items():
            for part in self._split(name, text, chunk_size):
                self.chunks.append(part)
                self.sources.append(name)
        self._build_index()

    @staticmethod
    def _split(name: str, text: str, chunk_size: int) -> List[str]:
        """One part per section, longer sections in pieces. Each part starts with the document's title."""
        title = re.search(r"^# (.+)", text, re.M)
        heading = title.group(1) if title else name
        body = text.replace(title.group(0), "", 1) if title else text
        parts = []
        for section in re.split(r"^(?=## )", body, flags=re.M):
            words = section.split()
            if len(words) >= 8:  # skip empty sections
                parts += [f"{heading}\n{' '.join(words[i : i + chunk_size])}" for i in range(0, len(words), chunk_size)]
        return parts or [f"{heading}\n{body.strip()}"]

    def _build_index(self):
        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            self._embeddings = self._model.encode(self.chunks, show_progress_bar=False)
            self._embed = lambda t: self._model.encode([t])[0]
            print(f"  Indexed {len(self.chunks)} chunks from {len(set(self.sources))} documents (sentence-transformers)\n")
        except ImportError:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            self._embeddings = self._tfidf.fit_transform(self.chunks).toarray()
            self._embed = lambda t: self._tfidf.transform([t]).toarray()[0]
            print(f"  Indexed {len(self.chunks)} chunks from {len(set(self.sources))} documents (TF-IDF fallback)\n")

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """Return the top_k documents whose best part is closest to the question."""
        q = self._embed(query)
        scores = [
            np.dot(q, e) / (np.linalg.norm(q) * np.linalg.norm(e) + 1e-8)
            for e in self._embeddings
        ]
        best: Dict[str, List[int]] = {}  # document -> its parts, the best one first
        for i in sorted(range(len(scores)), key=lambda i: scores[i], reverse=True):
            if scores[i] > 0.05:
                best.setdefault(self.sources[i], []).append(i)
        return [
            {"text": self._text(name, parts), "source": name, "score": scores[parts[0]]}
            for name, parts in list(best.items())[:top_k]
        ]

    def _text(self, name: str, parts: List[int]) -> str:
        """The whole document, or the best parts of a long one, in the order of the document."""
        if len(self.docs[name].split()) <= self.max_words:
            return self.docs[name]
        chosen, words = [], 0
        for i in parts:
            words += len(self.chunks[i].split())
            if chosen and words > self.max_words:
                break
            chosen.append(i)
        return "\n\n".join(self.chunks[i] for i in sorted(chosen))


# ── Assistant ────────────────────────────────────────────────────────────────
class SecurityAssistant:
    SYSTEM = """You are an expert cybersecurity analyst assistant.
Answer questions ONLY based on the provided context documents.
If the information is not in the context, say "I don't have enough context to answer that question" — do not hallucinate.
Format answers clearly with bullet points where appropriate.
Always cite which document your answer comes from.
Keep every answer under 250 words."""

    def __init__(self, data_dir: str = DATA_DIR):
        print("=" * 65)
        print("  SECURITY ANALYST ASSISTANT — DEMO KIT")
        print("=" * 65)
        print(f"\n  Loading corpus from: {os.path.abspath(data_dir)}")
        docs = load_corpus(data_dir)
        if not docs:
            print(f"  ERROR: No .md files found in {data_dir}")
            sys.exit(1)
        print(f"  Found {len(docs)} documents")
        self.rag = RAGEngine(docs)
        self.provider, self.client = get_client()
        self.history: List[Dict] = []

    def ask(self, question: str) -> str:
        retrieved = self.rag.retrieve(question)

        if not retrieved:
            return "I don't have enough context in the knowledge base to answer that question."

        context = "\n\n".join(
            [f"[Source: {r['source']}]\n{r['text']}" for r in retrieved]
        )
        sources = sorted(set(r["source"] for r in retrieved))

        user_msg = f"Context:\n{context}\n\nQuestion: {question}"
        self.history.append({"role": "user", "content": user_msg})

        if self.client is None:
            answer = (
                f"[No API key — showing retrieval results]\n\n"
                f"Sources: {', '.join(sources)}\n\n"
                f"Top match (score {retrieved[0]['score']:.3f}):\n"
                f"{retrieved[0]['text'][:300]}..."
            )
        else:
            answer = self.client.chat(
                system=self.SYSTEM,
                messages=self.history[-7:],  # the last 3 exchanges and the new question
                max_tokens=1200,
            )

        self.history.append({"role": "assistant", "content": answer})

        print(f"\n  Sources: {', '.join(sources)}")
        return answer


# ── Demo Mode ────────────────────────────────────────────────────────────────
def run_demo(assistant: SecurityAssistant):
    queries = [
        ("CVE Deep Dive", "What is Log4Shell and how do I detect if it was exploited on my servers?"),
        ("Incident Response", "Our SOC received a phishing email with a suspicious attachment. Walk me through the first 30 minutes of response."),
        ("Threat Intelligence", "What techniques does APT29 use for initial access and lateral movement?"),
        ("Out of Scope", "How do I configure a Palo Alto firewall to block SQL injection attacks?"),
    ]
    for label, q in queries:
        print(f"\n{'─' * 65}")
        print(f"  [{label}]")
        print(f"  Q: {q}")
        print(f"\n  A: {assistant.ask(q)}")

    print(f"\n{'─' * 65}")
    print("\n  Demo complete. The 4th query demonstrates grounding —")
    print("  the assistant correctly declines when context isn't available.\n")


# ── Interactive Mode ─────────────────────────────────────────────────────────
def run_interactive(assistant: SecurityAssistant):
    print(f"\n  Interactive mode (provider: {assistant.provider})")
    print("  Type your questions. Commands: /quit to exit\n")
    while True:
        try:
            question = input("  You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            continue
        if question.lower() in ("/quit", "exit", "quit"):
            break
        print(f"\n  Assistant: {assistant.ask(question)}\n")


# ── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    assistant = SecurityAssistant()

    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_interactive(assistant)
    else:
        run_demo(assistant)
        print("=" * 65)
        print("  To run interactively:  python demo_assistant.py --interactive")
        print("  To add documents:      drop .md files into curriculum/stage4_genai/data/")
        print("=" * 65)
