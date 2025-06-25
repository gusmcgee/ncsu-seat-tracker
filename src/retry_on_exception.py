def retry_on_exception(retries=1):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(retries + 1):
                try:
                    retries_left = retries - attempt
                    kwargs["_retries_left"] = retries_left
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == retries:
                        raise
                        print(e)
        return wrapper
    return decorator