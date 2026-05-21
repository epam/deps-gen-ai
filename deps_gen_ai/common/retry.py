import functools
import logging
import random
import time
from typing import Callable, ParamSpec, TypeVar

__all__ = ["retry"]

T = TypeVar("T")
P = ParamSpec("P")

logger = logging.getLogger(__name__)


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    jitter: bool = False,
    exceptions: type[BaseException] | tuple[type[BaseException], ...] = Exception,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    if isinstance(exceptions, type):
        exceptions = (exceptions,)

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts - 1:
                        raise

                    # Calculate delay with exponential backoff and optional jitter
                    current_delay = delay * (backoff**attempt)
                    if jitter:
                        current_delay *= 0.5 + random.random() * 0.5

                    logger.warning(
                        "Function %s failed on attempt %d/%d. Retrying in %.2fs. Error: %s",
                        func.__name__,
                        attempt + 1,
                        max_attempts,
                        current_delay,
                        str(e),
                    )

                    time.sleep(current_delay)

            return None

        return wrapper

    return decorator
