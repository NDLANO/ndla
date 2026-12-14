from typing import Any

from ratelimit import sleep_and_retry  # type: ignore[import-untyped]


class RateLimiter:
    @classmethod
    def with_rate_limiter(cls, client: Any, ratelimiter: Any) -> Any:
        for key in cls.__dict__.keys():
            func_to_be_wrapped = cls.__dict__[key]
            if getattr(func_to_be_wrapped, "ratelimit_me", False):
                setattr(cls, key, sleep_and_retry(ratelimiter(func_to_be_wrapped)))

        return cls(client)  # type: ignore


def _ratelimit_me(func: Any) -> Any:
    func.ratelimit_me = True
    return func
