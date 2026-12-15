"""Run both services under the Make dev supervisor."""

import os
import signal
import socket
import subprocess
import sys
import time
from urllib.parse import urlsplit


def stop(signum, _frame):
    raise SystemExit(128 + signum)


def main():
    port = os.environ["PORT"]
    if port == "8000":
        raise SystemExit("Use a preview port other than 8000, which MarketApi needs.")
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    children = []
    try:
        api = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd="MarketApi",
        )
        children.append(api)
        deadline = time.monotonic() + 20
        while True:
            if api.poll() is not None or time.monotonic() >= deadline:
                raise SystemExit("MarketApi did not start on port 8000.")
            try:
                with socket.create_connection(("127.0.0.1", 8000), timeout=0.25):
                    break
            except OSError:
                time.sleep(0.1)

        command = [
            sys.executable, "-m", "streamlit", "run", "InsightLystics.py",
            "--server.address=0.0.0.0", f"--server.port={port}", "--server.headless=true",
            "--browser.gatherUsageStats=false",
        ]
        public_url = urlsplit(os.environ.get("FIGMA_PUBLIC_URL", ""))
        if public_url.scheme in ("https", "http") and public_url.hostname:
            command.extend([
                "--server.corsAllowedOrigins", f"{public_url.scheme}://{public_url.netloc}",
            ])
        if "--react" in sys.argv:
            command = ["node", "node_modules/vite/bin/vite.js", "--port", port]
        web = subprocess.Popen(command)
        children.append(web)
        while all(child.poll() is None for child in children):
            time.sleep(0.25)
        raise SystemExit("A preview service exited; see its logs above.")
    finally:
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
        for child in reversed(children):
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


if __name__ == "__main__":
    main()
