import argparse, json, os, sys, urllib.error, urllib.request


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
        description="Check whether a Facebook access token is valid using the Graph API."
    )
    parser.add_argument(
        "token",
        nargs="?",
        help="Facebook access token. Defaults to FACEBOOK_ACCESS_TOKEN environment variable.",
    )
    parser.add_argument(
        "--api-version",
        default=os.getenv("FACEBOOK_API_VERSION", "v22.0"),
        help="Facebook Graph API version to use (default: v22.0).",
    )
    args = parser.parse_args()

    token = args.token or os.getenv("FACEBOOK_ACCESS_TOKEN")
    if not token:
        print("No Facebook token provided. Pass it as an argument or set FACEBOOK_ACCESS_TOKEN.", file=sys.stderr)
        sys.exit(1)

    url = f"https://graph.facebook.com/{args.api_version}/me?fields=id,name,website,email&access_token={token}"
    status, data = fetch_json(url)

    print(f"HTTP status: {status}")
    if status is not None and status < 400:
        print("Token appears valid.")
        print(json.dumps(data, indent=2))
    else:
        print("Token appears invalid or the API returned an error.")
        print(json.dumps(data, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
