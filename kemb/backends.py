"""Ways to turn sentences into vectors. Each backend has:
  encode(texts, lang_code) -> float32 array (n, dim)
  token_stats(texts, lang_code) -> dict   (optional; how the tokenizer cuts this language)
"""
import json
import urllib.request

import numpy as np


class SentenceTransformersBackend:
    def __init__(self, spec, device=None, batch_size=64):
        from sentence_transformers import SentenceTransformer
        self.spec = spec
        self.batch_size = spec.get("batch_size", batch_size)
        self.model = SentenceTransformer(spec["id"], device=device,
                                         trust_remote_code=spec.get("trust_remote_code", False),
                                         revision=spec.get("revision"))
        if spec.get("max_seq_length"):
            self.model.max_seq_length = spec["max_seq_length"]

    def encode(self, texts, lang_code):
        kw = dict(self.spec.get("encode_kwargs", {}))
        if self.spec.get("prefix"):
            kw["prompt"] = self.spec["prefix"]
        E = self.model.encode(texts, batch_size=self.batch_size, convert_to_numpy=True,
                              normalize_embeddings=True, show_progress_bar=False, **kw)
        return np.asarray(E, dtype=np.float32)

    def token_stats(self, texts, lang_code):
        tok = self.model.tokenizer
        enc = tok(texts, add_special_tokens=False, truncation=False)["input_ids"]
        return _stats(enc, texts, getattr(tok, "unk_token_id", None), self.model.max_seq_length)


class SonarBackend:
    """SONAR text encoder (the NLLB family) through its transformers port. Needs the language code."""

    def __init__(self, spec, device=None, batch_size=32):
        import torch
        from transformers import AutoTokenizer
        from transformers.models.m2m_100.modeling_m2m_100 import M2M100Encoder
        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tok = AutoTokenizer.from_pretrained(spec["id"], revision=spec.get("revision"))
        self.enc = M2M100Encoder.from_pretrained(spec["id"], revision=spec.get("revision")).to(self.device).eval()
        self.batch_size = spec.get("batch_size", batch_size)
        self.max_len = spec.get("max_seq_length", 512)

    def encode(self, texts, lang_code):
        torch = self.torch
        self.tok.src_lang = lang_code
        order = np.argsort([-len(t) for t in texts])
        out = np.zeros((len(texts), self.enc.config.d_model), dtype=np.float32)
        with torch.inference_mode():
            for i in range(0, len(texts), self.batch_size):
                ix = order[i:i + self.batch_size]
                b = self.tok([texts[j] for j in ix], return_tensors="pt", padding=True,
                             truncation=True, max_length=self.max_len).to(self.device)
                h = self.enc(**b).last_hidden_state
                m = b.attention_mask.unsqueeze(-1)
                e = (h * m).sum(1) / m.sum(1)
                e = torch.nn.functional.normalize(e, dim=-1)
                out[ix] = e.float().cpu().numpy()
        return out

    def token_stats(self, texts, lang_code):
        self.tok.src_lang = lang_code
        enc = self.tok(texts, add_special_tokens=False, truncation=False)["input_ids"]
        return _stats(enc, texts, self.tok.unk_token_id, self.max_len)


class OllamaBackend:
    """Any server that speaks the ollama /api/embed format."""

    def __init__(self, spec, device=None, batch_size=32):
        self.url = spec.get("url", "http://127.0.0.1:11434/api/embed")
        self.name = spec["id"]
        self.batch_size = spec.get("batch_size", batch_size)

    def encode(self, texts, lang_code):
        out = []
        for i in range(0, len(texts), self.batch_size):
            body = json.dumps({"model": self.name, "input": texts[i:i + self.batch_size]}).encode()
            req = urllib.request.Request(self.url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                out.extend(json.load(r)["embeddings"])
        E = np.asarray(out, dtype=np.float32)
        return E / np.clip(np.linalg.norm(E, axis=1, keepdims=True), 1e-12, None)


def _stats(ids, texts, unk_id, max_len):
    n_tok = np.array([len(x) for x in ids])
    n_chr = np.array([max(len(t), 1) for t in texts])
    unk = sum(sum(1 for t in x if t == unk_id) for x in ids) if unk_id is not None else 0
    return {"tokens_per_sentence": float(n_tok.mean()),
            "chars_per_token": float(n_chr.sum() / max(n_tok.sum(), 1)),
            "unknown_token_share": float(unk / max(n_tok.sum(), 1)),
            "over_max_length_share": float((n_tok + 2 > max_len).mean()) if max_len else 0.0}


BACKENDS = {"sentence-transformers": SentenceTransformersBackend, "sonar": SonarBackend, "ollama": OllamaBackend}


def make(spec, device=None):
    return BACKENDS[spec.get("backend", "sentence-transformers")](spec, device=device)
