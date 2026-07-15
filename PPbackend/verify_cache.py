import argparse
import json
import time
import urllib.error
import urllib.request
from urllib.parse import urljoin

import redis
import config


def make_request(path, token=None, method="GET", body=None, base_url=None):
    url = urljoin(base_url, path)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    request_obj = urllib.request.Request(url, data=data, method=method)
    request_obj.add_header("Accept", "application/json")
    if body is not None:
        request_obj.add_header("Content-Type", "application/json")
    if token:
        request_obj.add_header("Authorization", f"Bearer {token}")

    with urllib.request.urlopen(request_obj, timeout=15) as response:
        payload = response.read().decode("utf-8")
        return json.loads(payload)


def timed_request(path, token, base_url):
    start = time.perf_counter()
    result = make_request(path, token=token, method="GET", base_url=base_url)
    elapsed = (time.perf_counter() - start) * 1000
    return result, elapsed


def list_cache_keys(pattern):
    try:
        client = redis.Redis.from_url(config.REDIS_CACHE_URL, decode_responses=True, socket_timeout=2)
        return list(client.keys(pattern))
    except Exception:
        return []


def main():
    parser = argparse.ArgumentParser(description="Verify Redis cache behavior for the Flask API.")
    parser.add_argument("--token", required=True, help="JWT token for the student account.")
    parser.add_argument("--base-url", default="http://localhost:5000/api/", help="Base API URL.")
    parser.add_argument("--invalidate-profile", action="store_true", help="Trigger a student profile update to invalidate cache.")
    parser.add_argument("--phone", help="Phone number to send when invalidating the profile.")
    args = parser.parse_args()

    base_url = args.base_url if args.base_url.endswith("/") else args.base_url + "/"
    endpoint = "student/placement-drives"

    print("Requesting endpoint the first time (expect DB fetch)...")
    _, first_ms = timed_request(endpoint, args.token, base_url)
    print(f"First request took {first_ms:.1f} ms")

    print("Requesting endpoint a second time (expect Redis cache hit)...")
    _, second_ms = timed_request(endpoint, args.token, base_url)
    print(f"Second request took {second_ms:.1f} ms")

    if args.invalidate_profile:
        print("Invalidating cache by updating student profile...")
        profile = make_request("student/profile", token=args.token, method="GET", base_url=base_url)
        phone_value = args.phone or profile.get("data", {}).get("phone") or "0000000000"
        make_request("student/profile", token=args.token, method="PUT", body={"phone": phone_value}, base_url=base_url)
        print("Profile update sent.")

        print("Requesting endpoint after invalidation (expect DB refresh)...")
        _, third_ms = timed_request(endpoint, args.token, base_url)
        print(f"Third request took {third_ms:.1f} ms")
    else:
        third_ms = None

    print("")
    print("Redis cache key summary:")
    for prefix in ["drives:*", "companies:*", "students:*", "student_profile:*"]:
        keys = list_cache_keys(prefix)
        print(f"  {prefix}: {len(keys)} keys")
        if keys:
            print(f"    {keys[:10]}")

    print("")
    print("Summary:")
    print(f"  First request: {first_ms:.1f} ms")
    print(f"  Second request: {second_ms:.1f} ms")
    if third_ms is not None:
        print(f"  After invalidation: {third_ms:.1f} ms")
    if second_ms < first_ms:
        print("  Cache hit observed on second request.")
    else:
        print("  Cache hit not observed; verify Redis availability and endpoint decorator.")


if __name__ == "__main__":
    main()
