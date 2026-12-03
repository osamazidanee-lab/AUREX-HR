import hashlib
import json

from zkdesk import selfupdate


def test_is_newer():
    assert selfupdate.is_newer("5.3.0", "5.2.1")
    assert not selfupdate.is_newer("5.2.1", "5.2.1")
    assert not selfupdate.is_newer("5.2.0", "5.2.1")
    assert selfupdate.is_newer("5.10.0", "5.9.9")


def test_check_no_repo_configured(monkeypatch):
    monkeypatch.setattr(selfupdate, "MANIFEST_URL", "")
    assert selfupdate.check("5.2.1") is None


def test_check_parses_manifest(monkeypatch):
    payload = json.dumps({"version": "5.3.0", "url": "https://example/x.exe", "sha256": "ab", "notes": "تحديث"}).encode()

    class R:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return payload

    monkeypatch.setattr(selfupdate, "MANIFEST_URL", "https://x/latest.json")
    monkeypatch.setattr(selfupdate.urllib.request, "urlopen", lambda *a, **k: R())
    info = selfupdate.check("5.2.1")
    assert info["version"] == "5.3.0"


def test_check_returns_none_when_not_newer(monkeypatch):
    payload = json.dumps({"version": "5.2.1", "url": "x", "sha256": "ab"}).encode()

    class R:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return payload

    monkeypatch.setattr(selfupdate, "MANIFEST_URL", "https://x/latest.json")
    monkeypatch.setattr(selfupdate.urllib.request, "urlopen", lambda *a, **k: R())
    assert selfupdate.check("5.2.1") is None


def test_download_verifies_sha256(tmp_path, monkeypatch):
    data = b"hello world"
    good = hashlib.sha256(data).hexdigest()

    class R:
        def __init__(self, d):
            self.d, self.sent = d, False
            self.headers = {"Content-Length": str(len(d))}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, n=0):
            if self.sent:
                return b""
            self.sent = True
            return self.d

    monkeypatch.setattr(selfupdate, "tempfile", __import__("tempfile"))
    monkeypatch.setattr(selfupdate.tempfile, "gettempdir", lambda: str(tmp_path))
    monkeypatch.setattr(selfupdate.urllib.request, "urlopen", lambda *a, **k: R(data))
    path = selfupdate.download({"url": "https://x/f.exe", "sha256": good, "version": "5.3.0"})
    assert open(path, "rb").read() == data

    monkeypatch.setattr(selfupdate.urllib.request, "urlopen", lambda *a, **k: R(data))
    try:
        selfupdate.download({"url": "https://x/f.exe", "sha256": "0" * 64, "version": "5.3.0"})
        assert False
    except selfupdate.UpdateError:
        pass
