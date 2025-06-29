"""
Decorator for automatic exception handling with retry logic.
"""


def retry_on_exception(retries=1):
    """
    Decorator that retries a function call on exception.

    Args:
        retries (int): Maximum number of retry attempts.

    Returns:
        function: Decorated function with retry logic.
    """

    def decorator(func):
        """Inner decorator function."""

        def wrapper(*args, **kwargs):
            """
            Wrapper that implements retry logic.

            Injects '_retries_left' parameter into function calls to track
            remaining retry attempts.
            """
            for attempt in range(retries + 1):
                try:
                    retries_left = retries - attempt
                    kwargs["_retries_left"] = retries_left
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == retries:
                        raise

        return wrapper

    return decorator
