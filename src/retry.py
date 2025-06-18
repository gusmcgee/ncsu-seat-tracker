def retry_on_exception(retries=1):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == retries:
                        raise
        return wrapper
    return decorator