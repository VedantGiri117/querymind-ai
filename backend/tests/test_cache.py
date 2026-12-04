import unittest
from unittest.mock import patch

from app.core.cache import ttl_cache


class TestTTLCache(unittest.TestCase):
    def test_cache_hit(self):

        calls = []

        @ttl_cache(ttl_seconds=300)
        def load_data():

            calls.append(1)

            return {"value": 42}

        self.assertEqual(
            load_data(),
            load_data(),
        )

        self.assertEqual(len(calls), 1)

        self.assertEqual(
            load_data.cache_info()["hits"],
            1,
        )

    def test_different_arguments(self):

        @ttl_cache()
        def calculate(value):
            return value * 2

        self.assertEqual(calculate(5), 10)
        self.assertEqual(calculate(10), 20)

        self.assertEqual(
            calculate.cache_info()["misses"],
            2,
        )

    def test_default_arguments(self):

        @ttl_cache()
        def load(schema="retail"):
            return schema

        load()
        load("retail")
        load(schema="retail")

        self.assertEqual(
            load.cache_info()["hits"],
            2,
        )

    def test_ttl_expiration(self):

        with patch("app.core.cache.monotonic") as clock:
            clock.return_value = 100

            @ttl_cache(ttl_seconds=60)
            def load():
                return clock.return_value

            self.assertEqual(load(), 100)

            clock.return_value = 130

            self.assertEqual(load(), 100)

            clock.return_value = 160

            self.assertEqual(load(), 160)

            self.assertEqual(
                load.cache_info()["misses"],
                2,
            )

    def test_lru_eviction(self):

        @ttl_cache(maxsize=2)
        def calculate(value):
            return value

        calculate(1)
        calculate(2)
        calculate(1)
        calculate(3)

        info = calculate.cache_info()

        self.assertEqual(info["size"], 2)
        self.assertEqual(info["evictions"], 1)

        calculate(2)

        self.assertEqual(
            calculate.cache_info()["misses"],
            4,
        )

    def test_defensive_copy(self):

        @ttl_cache()
        def load():
            return {"items": [1, 2, 3]}

        result = load()
        result["items"].append(4)

        cached = load()

        self.assertEqual(
            cached["items"],
            [1, 2, 3],
        )

        cached["items"].append(5)

        self.assertEqual(
            load()["items"],
            [1, 2, 3],
        )

    def test_cache_clear(self):

        @ttl_cache()
        def load():
            return 42

        load()
        load()

        load.cache_clear()

        info = load.cache_info()

        self.assertEqual(info["hits"], 0)
        self.assertEqual(info["misses"], 0)
        self.assertEqual(info["size"], 0)

    def test_exceptions_not_cached(self):

        @ttl_cache()
        def load():
            raise RuntimeError("Database unavailable")

        for _ in range(2):
            with self.assertRaises(RuntimeError):
                load()

        info = load.cache_info()

        self.assertEqual(info["misses"], 2)
        self.assertEqual(info["size"], 0)

    def test_invalid_configuration(self):

        with self.assertRaises(ValueError):
            ttl_cache(ttl_seconds=0)

        with self.assertRaises(ValueError):
            ttl_cache(maxsize=0)

    def test_hit_rate(self):

        @ttl_cache()
        def load():
            return 42

        for _ in range(10):
            load()

        self.assertEqual(
            load.cache_info()["hit_rate_pct"],
            90.0,
        )


if __name__ == "__main__":
    unittest.main()
