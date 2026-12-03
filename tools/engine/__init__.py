"""The payload engine. It reads one payload and the reference pack, runs the shared rule library, and writes a result.

It never reads a case specification, the truth files, the labels or the answer key. tests/engine/test_guard.py and the
runtime guard in guard.py enforce that.
"""
