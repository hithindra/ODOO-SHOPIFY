from typing import Callable


def route(
    *_args: object, **_kwargs: object
) -> Callable[[Callable[..., object]], Callable[..., object]]:  # pragma: no cover
    def decorator(func: Callable[..., object]) -> Callable[..., object]:
        return func

    return decorator


class Controller:  # pragma: no cover
    """Stub base controller class used in Odoo addons for route handlers."""
    pass


class request:  # pragma: no cover
    """Minimal request stub for code that references `http.request` in demos."""
    pass


__all__ = ["route", "Controller", "request"]
