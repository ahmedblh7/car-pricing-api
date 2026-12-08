"""Check that a running API answers. Usage: python scripts/smoke_test.py http://localhost:8000"""

import json
import sys
import time
import urllib.request

from pricing.api.schemas import EXAMPLE_CONTRACT


def call(url: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload else None
    request = urllib.request.Request(url, data=data, headers={"content-type": "application/json"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.load(response)


def wait_for_health(base_url: str, timeout_seconds: int = 120) -> None:
    deadline = time.monotonic() + timeout_seconds
    while True:
        try:
            assert call(f"{base_url}/health") == {"status": "ok"}
            return
        except OSError:
            if time.monotonic() > deadline:
                raise
            time.sleep(2)


def main(base_url: str) -> None:
    wait_for_health(base_url)
    result = call(f"{base_url}/predict", EXAMPLE_CONTRACT)
    assert set(result) == {"frequency", "amount", "premium"}, result
    print(f"OK: {result}")


if __name__ == "__main__":
    main(sys.argv[1].rstrip("/"))
