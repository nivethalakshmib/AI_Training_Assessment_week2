"""
Embedding backends.

  * MiniLMEmbedder   - the real thing: sentence-transformers 'all-MiniLM-L6-v2'
                       (384-dim, downloaded once from Hugging Face).
  * OfflineEmbedder  - a tiny, deterministic STAND-IN used only when the model
                       cannot be downloaded (no internet / blocked host).
                       It maps words to hand-written concept groups plus a small
                       hashed bag-of-words part. It is NOT a learned model; it
                       exists so the project still runs end-to-end offline.
"""
import re
import zlib
import numpy as np

STOPWORDS = {
    "i", "my", "me", "we", "you", "is", "are", "the", "to", "a", "an", "for", "of",
    "in", "on", "at", "do", "does", "how", "when", "where", "what", "who", "can",
    "cannot", "from", "and", "or", "get", "who", "it", "be", "will", "up",
}


def tokenize(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def content_words(text):
    return [t for t in tokenize(text) if t not in STOPWORDS]


class MiniLMEmbedder:
    name = "sentence-transformers / all-MiniLM-L6-v2"

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def encode(self, texts):
        return np.asarray(self.model.encode(list(texts)), dtype=float)


# word -> concept groups (meaning, not spelling)
CONCEPTS = {
    "auth": "password passwords passcode login log signin sign credentials credential forgot "
            "forgotten reset locked unlock access authenticate username",
    "network": "vpn network connect connection internet wifi tunnel",
    "device": "laptop computer pc slow slowly sluggish performance freezing hang",
    "software": "software install installed installation application app program license",
    "remote": "remote remotely home wfh hybrid telework telecommute office",
    "policy": "policy policies rules rule guidelines guideline regulations",
    "leave": "leave holiday holidays vacation annual pto days",
    "sick": "sick illness unwell medical ill",
    "contact": "emergency contact details update address phone",
    "salary": "salary pay paid payday wages wage credited deposited credit deposit bank",
    "payslip": "payslip payslips slip statement download",
    "tax": "tax taxes declaration investment submit",
    "expense": "expense expenses reimbursement reimbursed claim refund",
}
_WORD2CONCEPT = {w: i for i, ws in enumerate(CONCEPTS.values()) for w in ws.split()}


class OfflineEmbedder:
    name = "OFFLINE STAND-IN (hand-built concept groups, not a learned model)"
    HASH_DIM = 128

    def encode(self, texts):
        out = []
        for text in texts:
            vec = np.zeros(len(CONCEPTS) + self.HASH_DIM)
            for w in content_words(text):
                if w in _WORD2CONCEPT:
                    vec[_WORD2CONCEPT[w]] += 1.0
                vec[len(CONCEPTS) + zlib.crc32(w.encode()) % self.HASH_DIM] += 0.3
            out.append(vec)
        return np.vstack(out)


def get_embedder(backend="auto"):
    """backend: 'minilm', 'offline' or 'auto' (try MiniLM, fall back to offline)."""
    if backend == "offline":
        return OfflineEmbedder()
    try:
        return MiniLMEmbedder()
    except Exception as exc:  # no package, no internet, host blocked ...
        if backend == "minilm":
            raise
        print(f"[warn] could not load MiniLM ({type(exc).__name__}); using the offline stand-in.\n")
        return OfflineEmbedder()
