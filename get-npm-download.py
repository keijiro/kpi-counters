#!/usr/bin/env python3
import json
import time
from urllib.parse import quote
from urllib.request import Request, urlopen

USER = "keijiro"
PERIOD = "2025-01-01:2025-12-31"

RETRY_LIMIT = 3
WAIT_MS = 2000


def fetch_json(url, headers=None):
    req = Request(url, headers=headers or {})
    with urlopen(req, timeout=30) as resp:
        content_type = resp.headers.get("content-type", "")
        if "application/json" not in content_type:
            raise RuntimeError(f"Unexpected content-type: {content_type}")
        return json.loads(resp.read().decode("utf-8"))


def main():
    user_info = fetch_json(
        f"https://registry.npmjs.org/-/user/{USER}/package"
    )
    package_names = list(user_info.keys())

    safe_period = PERIOD.replace("/", "-").replace(":", "-")
    out_path = f"npm-downloads-{safe_period}.csv"
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("package,downloads\n")
        print("package,downloads")

        for name in package_names:
            url = (
                "https://api.npmjs.org/downloads/point/"
                f"{PERIOD}/{quote(name)}"
            )

            success = False
            count = ""

            for attempt in range(1, RETRY_LIMIT + 1):
                try:
                    data = fetch_json(
                        url,
                        headers={
                            "User-Agent": "keijiro-npm-downloads/1.0",
                        },
                    )
                    count = data.get("downloads", "")
                    success = True
                    break
                except Exception as e:
                    print(f"{name}: attempt {attempt} failed ({e})")
                    time.sleep(WAIT_MS / 1000)

            if not success:
                print(f"{name}: failed after {RETRY_LIMIT} attempts")
                continue

            line = f"{name},{count}\n"
            f.write(line)
            print(line, end="")
            time.sleep(WAIT_MS / 1000)


if __name__ == "__main__":
    main()
