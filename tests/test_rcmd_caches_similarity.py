import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
os.chdir(REPO_ROOT)

import app  # noqa: E402


def test_rcmd_computes_similarity_once(monkeypatch):
    """rcmd() should reuse the loaded data/similarity across calls.

    Before this fix, rcmd() treated data/similarity as local variables, so the
    "already loaded" check always raised UnboundLocalError and create_similarity()
    was re-run on every request.
    """
    calls = {"n": 0}
    real_create_similarity = app.create_similarity

    def counted():
        calls["n"] += 1
        return real_create_similarity()

    # Force a cold cache so the test controls the first load.
    monkeypatch.setattr(app, "data", None, raising=False)
    monkeypatch.setattr(app, "similarity", None, raising=False)
    monkeypatch.setattr(app, "create_similarity", counted)

    first = app.rcmd("avatar")
    second = app.rcmd("spectre")

    assert isinstance(first, list) and len(first) > 0
    assert isinstance(second, list) and len(second) > 0
    assert calls["n"] == 1
