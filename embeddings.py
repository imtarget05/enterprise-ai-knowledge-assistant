"""Local document/query embeddings with a deterministic offline fallback."""

from __future__ import annotations

from functools import lru_cache
import hashlib
import math
from pathlib import Path
import re

import config


@lru_cache(maxsize=1)
def _model():
    model_location = Path(config.EMBEDDING_MODEL).expanduser()
    if model_location.is_dir():
        local_model_path = str(model_location)
    else:
        from huggingface_hub import snapshot_download

        local_model_path = snapshot_download(
            repo_id=config.EMBEDDING_MODEL,
            local_files_only=not config.EMBEDDING_MODEL_ALLOW_DOWNLOAD,
        )
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(local_model_path)


def _fallback(text: str) -> list[float]:
    """Build a deterministic lexical vector that can retrieve shared terms offline."""
    tokens = re.findall(r"[\wÀ-ỹ]+", text.casefold())
    vector = [0.0] * config.EMBEDDING_DIM
    features = [(token, 1.0) for token in tokens]
    features.extend((f"{left} {right}", 0.5) for left, right in zip(tokens, tokens[1:]))
    for feature, weight in features:
        digest = hashlib.sha256(feature.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % config.EMBEDDING_DIM
        vector[index] += weight
    norm = math.sqrt(sum(value * value for value in vector))
    if norm:
        vector = [value / norm for value in vector]
    return vector


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    try:
        return _model().encode(texts, normalize_embeddings=True).tolist()
    except Exception:
        return [_fallback(text) for text in texts]
