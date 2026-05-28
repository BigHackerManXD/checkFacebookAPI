import argparse
import json
import os
import sys
import urllib.error
import urllib.request


def fetch_json(url: str):
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            data = {"raw": body}
        return exc.code, data
    except urllib.error.URLError as exc:
        return None, {"error": {"type": "URLError", "message": str(exc.reason)}}


def main():
    parser = argparse.ArgumentParser(
        description="Check granted Facebook permissions for a token."
    )
    parser.add_argument(
        "token",
        nargs="?",
        help="Facebook access token. Defaults to FACEBOOK_ACCESS_TOKEN environment variable.",
    )
    args = parser.parse_args()

    token = args.token or os.getenv("FACEBOOK_ACCESS_TOKEN")
    if not token:
        print("No Facebook token provided. Pass it as an argument or set FACEBOOK_ACCESS_TOKEN.", file=sys.stderr)
        sys.exit(1)

    url = f"https://graph.facebook.com/me/permissions?access_token={token}"
    status, data = fetch_json(url)

    print(f"HTTP status: {status}")
    if status is not None and status < 400:
        for item in data.get("data", []):
            if "instagram" in item.get("permission", ""):
                print(f"{item['permission']}: {item['status']}")
    else:
        print(json.dumps(data, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
