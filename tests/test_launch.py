import socket

import pytest

from dinex import launch


def test_loopback_setting_uses_wifi_for_a_lan_server(monkeypatch):
    monkeypatch.setattr(launch, "lan_address", lambda: "192.168.0.101")
    assert (
        launch.browser_origin("http://127.0.0.1:8000", "0.0.0.0", 8123)
        == "http://192.168.0.101:8123"
    )
    assert (
        launch.browser_origin("http://0.0.0.0:8000", "0.0.0.0", 80)
        == "http://192.168.0.101"
    )
    monkeypatch.setattr(launch, "lan_address", lambda: None)
    assert (
        launch.browser_origin("http://localhost:8000", "0.0.0.0", 8123)
        == "http://127.0.0.1:8123"
    )


@pytest.mark.parametrize(
    ("configured", "host", "port", "expected"),
    [
        ("http://127.0.0.1:8000", "127.0.0.1", 8100, "http://127.0.0.1:8100"),
        ("http://localhost:8000", "127.0.0.1", 8100, "http://localhost:8100"),
        ("http://127.0.0.1:8000", "192.168.0.7", 8000, "http://192.168.0.7:8000"),
        ("http://192.168.137.1:8000", "0.0.0.0", 8000, "http://192.168.137.1:8000"),
        ("https://dine.example:443", "127.0.0.1", 8000, "https://dine.example"),
        ("https://dine.example:8443", "127.0.0.1", 8000, "https://dine.example:8443"),
        ("http://[::1]:8000", "::1", 8100, "http://[::1]:8100"),
    ],
)
def test_explicit_and_local_origins(configured, host, port, expected):
    assert launch.browser_origin(configured, host, port) == expected


def test_hotspot_without_default_route(monkeypatch):
    def offline(*args, **kwargs):
        raise OSError("No default route")

    monkeypatch.setattr(socket, "socket", offline)
    monkeypatch.setattr(socket, "gethostname", lambda: "station")
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *_: [
            (socket.AF_INET, socket.SOCK_STREAM, 0, "", (ip, 0))
            for ip in ("127.0.0.1", "169.254.20.3", "192.168.137.1")
        ],
    )
    assert launch.lan_address() == "192.168.137.1"
    monkeypatch.setattr(socket, "getaddrinfo", offline)
    assert launch.lan_address() is None
