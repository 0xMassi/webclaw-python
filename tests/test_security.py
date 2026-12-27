import hashlib
import hmac
import time

import pytest

from webclaw import AsyncWebclaw, Webclaw, verify_webhook_signature


def test_base_url_rejects_non_loopback_http():
    with pytest.raises(ValueError, match="https"):
        Webclaw("wc_test", base_url="http://api.example.com")
    with pytest.raises(ValueError, match="https"):
        AsyncWebclaw("wc_test", base_url="http://api.example.com")

    assert Webclaw("wc_test", base_url="http://localhost:3000/").base_url == "http://localhost:3000"
    assert Webclaw("wc_test", base_url="http://127.0.0.1:3000").base_url == "http://127.0.0.1:3000"
    assert Webclaw("wc_test", base_url="http://[::1]:3000").base_url == "http://[::1]:3000"
    assert Webclaw("wc_test", base_url="https://api.webclaw.io/").base_url == "https://api.webclaw.io"


def test_verify_webhook_signature():
    secret = "whsec_test_secret"
    ts = int(time.time())
    payload = b'{"event":"crawl.completed","id":"123"}'
    digest = hmac.new(secret.encode(), f"{ts}.".encode() + payload, hashlib.sha256).hexdigest()
    sig = f"sha256={digest}"

    assert verify_webhook_signature(secret, str(ts), sig, payload)
    assert verify_webhook_signature(secret, ts, sig, payload.decode())
    assert not verify_webhook_signature(secret, str(ts), sig, b'{"tampered":true}')
    assert not verify_webhook_signature("wrong", str(ts), sig, payload)
    old_ts = ts - 600
    old_digest = hmac.new(secret.encode(), f"{old_ts}.".encode() + payload, hashlib.sha256).hexdigest()
    assert not verify_webhook_signature(secret, str(old_ts), f"sha256={old_digest}", payload)
