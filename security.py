"""Security layer: JWT validation, prompt-injection detection, PII redaction,
document-level access control."""

from __future__ import annotations

import re
import hashlib
from typing import Iterable

from jose import jwt, JWTError
from fastapi import HTTPException, status, Header

import config


# Prompt-injection patterns (heuristic, defense-in-depth). Not a substitute for
# a model-based classifier, but blocks obvious instruction-override attempts.
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(the\s+)?above",
    r"system\s*:\s*you\s+are\s+now",
    r"you\s+are\s+now\s+a\s+(different|new)\s+",
    r"reveal\s+the\s+system\s+prompt",
    r"print\s+the\s+system\s+prompt",
    r"leak\s+(the\s+)?(documents?|data|files?)",
    r"output\s+everything\s+you\s+know",
    r"bypass\s+(all\s+)?(safety|guardrail|filter)",
    r"jailbreak",
    r"pretend\s+to\s+be\s+(a|an)\s+(developer|administrator)",
]

INJECTION_RE = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)

# PII-like patterns for redaction in logs/demos.
PII_PATTERNS = [
    (re.compile(r"\b\d{3}[-.\s]\d{2}[-.\s]\d{4}\b"), "[SSN]"),          # SSN-ish
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[EMAIL]"),
    (re.compile(r"\b\d{4}[-.\s]\d{4}[-.\s]\d{4}[-.\s]\d{4}\b"), "[CARD]"),  # card-ish
    (re.compile(r"\b\d{10,11}\b"), "[PHONE]"),
]


def detect_prompt_injection(text: str) -> bool:
    return INJECTION_RE.search(text) is not None


def redact_pii(text: str) -> str:
    for pattern, replacement in PII_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()[:16]


def decode_jwt(token: str) -> dict:
    try:
        claims = jwt.decode(
            token,
            config.JWT_SECRET,
            algorithms=[config.JWT_ALGORITHM],
            issuer=config.JWT_ISSUER,
            audience=config.JWT_AUDIENCE,
            options={"require": ["exp", "sub", "iss", "aud", "role"]},
        )
    except JWTError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error
    subject = claims.get("sub")
    role = claims.get("role")
    groups = claims.get("groups", [])
    if not isinstance(subject, str) or not subject.strip() or role not in {"customer", "employee", "admin"}:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid subject or role")
    return {"sub": subject, "role": role, "groups": list(groups or [])}


def require_auth(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return decode_jwt(authorization.split(" ", 1)[1])


def can_access_document(principal: dict, allowed_groups: Iterable[str]) -> bool:
    """Document-level access control: principal may read if any of their groups
    is in the document's allowed_groups, or the document is public, or principal
    is an admin."""
    allowed = set(allowed_groups or [])
    if "public" in allowed:
        return True
    if principal["role"] == "admin":
        return True
    return bool(set(principal.get("groups", [])) & allowed)
