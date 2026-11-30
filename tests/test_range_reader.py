"""RangeReader tests with a stub session (no network, no credentials)."""
import sys
from pathlib import Path

import numpy as np
import importlib.util

spec = importlib.util.spec_from_file_location(
    "nisar04", Path(__file__).resolve().parents[1] / "src" / "04_nisar.py")
nisar04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nisar04)

DATA = bytes(range(256)) * 100  # 25,600 bytes of known content


class StubResponse:
    def __init__(self, content, content_range):
        self.content = content
        self.headers = {"Content-Range": content_range}

    def raise_for_status(self):
        pass

    def close(self):
        pass


class StubSession:
    def get(self, url, headers=None, timeout=None):
        rng = headers["Range"].removeprefix("bytes=")
        a, b = (int(v) for v in rng.split("-"))
        return StubResponse(DATA[a:b + 1], f"bytes {a}-{b}/{len(DATA)}")


def test_range_reader_seek_and_read():
    r = nisar04.RangeReader(StubSession(), "https://example.invalid/x.h5")
    assert r.seek(0, 2) == len(DATA)
    r.seek(100)
    assert r.read(50) == DATA[100:150]
    r.seek(250)
    buf = bytearray(20)
    n = r.readinto(buf)
    assert n == 20 and bytes(buf) == DATA[250:270]
    # read across an internal block boundary and past EOF
    r.BLOCK = 64
    r._cache.clear()
    r.seek(60)
    assert r.read(140) == DATA[60:200]
    r.seek(len(DATA) - 10)
    assert r.read(50) == DATA[-10:]
