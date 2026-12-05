"""Local & LAN launcher for Neuro Diet - Health (laptop + mobile access)."""

import os
import socket
import uvicorn


def _get_lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    lan_ip = _get_lan_ip()
    print("=" * 60)
    print(" Neuro Diet - Health is starting!")
    print(f" Laptop URL : http://127.0.0.1:{port}")
    print(f" Mobile URL : http://{lan_ip}:{port}  (same Wi-Fi)")
    print("=" * 60)
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True, reload_dirs=["app"])
