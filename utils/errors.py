from functools import wraps


def checked(func):
    """Keep the failing stage visible without logging credentials or records."""
    @wraps(func)
    def run(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            raise RuntimeError(f"{func.__name__} gagal ({type(exc).__name__})") from exc
    return run
