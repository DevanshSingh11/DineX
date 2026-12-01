"""Choose the browser and QR origin when starting the DineX server."""

import ipaddress
import socket
import webbrowser
from dataclasses import replace
from urllib.parse import urlsplit

import uvicorn

from .app import create_app


def _ipv4_candidates():
    # Selecting a UDP route does not send a packet. Windows can also have
    # a Wi-Fi/hotspot interface on a local network without a default route.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))
            preferred = probe.getsockname()[0]
    except OSError:
        pass
    else:
        yield preferred
    try:
        addresses = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
    except OSError:
        return
    for entry in addresses:
        yield entry[4][0]


def lan_address():
    for address in _ipv4_candidates():
        ip = ipaddress.IPv4Address(address)
        if not (
            ip.is_loopback or ip.is_unspecified or ip.is_link_local or ip.is_multicast
        ):
            return address
    return None


def browser_origin(configured, host, port):
    url = urlsplit(configured)
    local = {"localhost", "127.0.0.1", "::1"}
    if url.hostname in {"0.0.0.0", "::"} or (
        url.scheme == "http" and url.hostname in local
    ):
        if host == "0.0.0.0":
            address = lan_address() or "127.0.0.1"
        elif host == "::":
            address = "::1"
        elif host == "localhost" and url.hostname in local:
            address = url.hostname
        elif host == "127.0.0.1" and url.hostname == "localhost":
            address = "localhost"
        else:
            address = host
    else:
        # A configured LAN IP, DNS name or reverse-proxy URL takes priority.
        address, port = url.hostname, url.port
    authority = f"[{address}]" if ":" in address else address
    if port is not None and port != (443 if url.scheme == "https" else 80):
        authority += f":{port}"
    return f"{url.scheme}://{authority}"


def serve(cfg, host, port, *, open_browser=False):
    app = create_app(cfg)

    class DineXServer(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets=sockets)
            if not self.started:
                return
            bound_port = self.servers[0].sockets[0].getsockname()[1]
            url = browser_origin(cfg.public_url, host, bound_port)
            app.state.cfg = replace(cfg, public_url=url)
            print(f"Open DineX at {url}", flush=True)
            if host in {"0.0.0.0", "::"} and urlsplit(url).hostname in {
                "127.0.0.1",
                "::1",
            }:
                print(
                    "PC access only. Connect to Wi-Fi and restart for phone access.",
                    flush=True,
                )
            if open_browser:
                try:
                    webbrowser.open(url)
                except (OSError, webbrowser.Error):
                    print("Open the address above in your browser.", flush=True)

    DineXServer(uvicorn.Config(app, host=host, port=port, proxy_headers=False)).run()
