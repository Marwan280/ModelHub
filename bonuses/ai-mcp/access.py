"""Credentials are bound to one pre-provisioned ModelHub project."""
import hashlib
import hmac
import os
import re
from contextvars import ContextVar
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Access:
    caller: str
    project: str
    can_write: bool


current_access: ContextVar[Access] = ContextVar("current_access")


@lru_cache
def accounts():
    entries = []
    for line in os.getenv("MODELHUB_MCP_ACCOUNTS", "").splitlines():
        if not line.strip():
            continue
        caller, project, mode, digest = line.strip().split(":")
        if (
            not re.fullmatch(r"[a-z0-9_-]{1,32}", caller)
            or not re.fullmatch(r"[a-f0-9]{32}", project)
            or mode not in {"read", "write"}
            or not re.fullmatch(r"[a-f0-9]{64}", digest)
        ):
            raise ValueError("Invalid ModelHub MCP account configuration.")
        entries.append((digest, Access(caller, project, mode == "write")))
    if len({digest for digest, _ in entries}) != len(entries):
        raise ValueError("ModelHub MCP account digests must be unique.")
    return tuple(entries)


def authenticate(header: str):
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        return None
    digest = hashlib.sha256(token.encode("ascii")).hexdigest()
    return next((scope for key, scope in accounts() if hmac.compare_digest(key, digest)), None)
