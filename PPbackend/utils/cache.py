import json
import functools
from urllib.parse import urlencode

import redis
from flask import request, jsonify, make_response
from flask_jwt_extended import get_jwt_identity
from redis.exceptions import RedisError

import config

_redis_client = None


def get_cache_client():
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis.Redis.from_url(
                config.REDIS_CACHE_URL,
                decode_responses=True,
                socket_timeout=2,
                socket_connect_timeout=2,
            )
            _redis_client.ping()
        except RedisError:
            _redis_client = None
    return _redis_client


def build_cache_key(prefix):
    sorted_params = []
    for key in sorted(request.args.keys()):
        values = request.args.getlist(key)
        for value in values:
            sorted_params.append((key, value))

    query_string = urlencode(sorted_params, doseq=True)
    user_id = get_jwt_identity()
    user_segment = f"user:{user_id}:" if user_id else ""
    cache_key = f"{prefix}:{user_segment}{request.path}"
    if query_string:
        cache_key += f"?{query_string}"
    return cache_key


def cache_response(timeout=300, key_prefix="cache"):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            client = get_cache_client()
            cache_key = build_cache_key(key_prefix)

            if client is not None:
                try:
                    cached_value = client.get(cache_key)
                    if cached_value:
                        data = json.loads(cached_value)
                        return jsonify(data), 200
                except RedisError:
                    pass

            result = fn(*args, **kwargs)
            response = make_response(result)
            payload = response.get_json(silent=True)
            status_code = response.status_code

            if (
                client is not None
                and status_code == 200
                and isinstance(payload, dict)
                and payload.get("success") is True
            ):
                try:
                    client.setex(cache_key, timeout, json.dumps(payload))
                except RedisError:
                    pass

            return response

        return wrapper

    return decorator


def invalidate_cache(key_prefix):
    client = get_cache_client()
    if client is None:
        return

    try:
        keys = client.keys(f"{key_prefix}:*")
        if keys:
            client.delete(*keys)
    except RedisError:
        pass
