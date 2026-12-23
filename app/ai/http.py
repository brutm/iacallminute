"""Sessione HTTP condivisa (keep-alive) per i provider remoti.

Con ``requests.post`` diretto ogni segmento apre una nuova connessione
TLS verso il provider: l'handshake costa 100-300 ms a chiamata. Una
``Session`` riusa le connessioni del pool fra una chiamata e l'altra; il
pool interno di urllib3 e' thread-safe, quindi i worker della pipeline
possono condividerla.
"""
from __future__ import annotations

import threading

import requests
from requests.adapters import HTTPAdapter

_lock = threading.Lock()
_session: requests.Session | None = None


def session() -> requests.Session:
    global _session
    if _session is None:
        with _lock:
            if _session is None:
                s = requests.Session()
                adapter = HTTPAdapter(pool_connections=8, pool_maxsize=8)
                s.mount("https://", adapter)
                s.mount("http://", adapter)
                s.trust_env = True
                _session = s
    return _session


def post(*args, **kwargs) -> requests.Response:
    return session().post(*args, **kwargs)


def get(*args, **kwargs) -> requests.Response:
    return session().get(*args, **kwargs)
