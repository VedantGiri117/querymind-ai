from collections import OrderedDict
from copy import deepcopy
from functools import wraps
from inspect import signature
from threading import RLock
from time import monotonic


def ttl_cache(
    ttl_seconds: float = 300,
    maxsize: int = 128,
):

    if ttl_seconds <= 0:
        raise ValueError("TTL must be positive.")

    if maxsize < 1:
        raise ValueError("Cache size must be positive.")

    def decorator(function):

        cache = OrderedDict()
        lock = RLock()

        function_signature = signature(function)

        hits = 0
        misses = 0
        evictions = 0

        @wraps(function)
        def wrapper(*args, **kwargs):

            nonlocal hits, misses, evictions

            bound = function_signature.bind(
                *args,
                **kwargs,
            )

            bound.apply_defaults()

            key = tuple(bound.arguments.items())

            with lock:
                now = monotonic()

                if key in cache:
                    expires_at, value = cache[key]

                    if now < expires_at:
                        hits += 1

                        cache.move_to_end(key)

                        return deepcopy(value)

                    del cache[key]

                misses += 1

                value = function(*args, **kwargs)

                cache[key] = (
                    monotonic() + ttl_seconds,
                    deepcopy(value),
                )

                cache.move_to_end(key)

                while len(cache) > maxsize:
                    cache.popitem(last=False)

                    evictions += 1

                return value

        def cache_clear():

            nonlocal hits, misses, evictions

            with lock:
                cache.clear()

                hits = 0
                misses = 0
                evictions = 0

        def cache_info():

            with lock:
                now = monotonic()

                active_entries = sum(
                    expires_at > now for expires_at, _ in cache.values()
                )

                requests = hits + misses

                return {
                    "hits": hits,
                    "misses": misses,
                    "evictions": evictions,
                    "size": len(cache),
                    "active_entries": active_entries,
                    "maxsize": maxsize,
                    "ttl_seconds": ttl_seconds,
                    "hit_rate_pct": round(
                        hits / requests * 100,
                        2,
                    )
                    if requests
                    else 0.0,
                }

        wrapper.cache_clear = cache_clear
        wrapper.cache_info = cache_info

        return wrapper

    return decorator
