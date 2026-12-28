"""Cuotas y turno de calculo. Todo vive en memoria porque el servidor es un solo proceso."""
import os
import threading
import time
from collections import deque
from contextlib import contextmanager

WINDOW_S = 300
PER_CLIENT = int(os.environ.get("RATE_PER_CLIENT", 30))    # calculos por visitante cada 5 minutos
PER_SERVER = int(os.environ.get("RATE_PER_SERVER", 150))   # entre todos, por si falsean el origen
MAX_QUEUE = 5          # calculando + esperando; los demas hilos quedan libres para responder
WAIT_S = 60

_hits: dict = {}
_lock = threading.Lock()
_turn = threading.RLock()                       # un calculo a la vez: la memoria no da para mas
_queue = threading.BoundedSemaphore(MAX_QUEUE)


class Busy(Exception):
    pass


def reset() -> None:
    with _lock:
        _hits.clear()


def allow(client: str) -> bool:
    """Anota una peticion y dice si cabe en la cuota."""
    now = time.monotonic()
    with _lock:
        for key in list(_hits):
            while _hits[key] and now - _hits[key][0] > WINDOW_S:
                _hits[key].popleft()
            if not _hits[key]:
                del _hits[key]
        mine = _hits.get(client, ())
        if len(mine) >= PER_CLIENT or sum(map(len, _hits.values())) >= PER_SERVER:
            return False
        _hits.setdefault(client, deque()).append(now)
        return True


@contextmanager
def turn():
    """Espera el turno de calculo, o lanza ``Busy``."""
    if not _queue.acquire(blocking=False):
        raise Busy()
    try:
        if not _turn.acquire(timeout=WAIT_S):
            raise Busy()
        try:
            yield
        finally:
            _turn.release()
    finally:
        _queue.release()
