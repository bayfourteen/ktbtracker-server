import functools
import logging
from typing import Callable

from django.utils.html import format_html
from django.utils.safestring import SafeString


def debug(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args_repr = [repr(a) for a in args]
        kwargs_repr = [f"{k}={v!r}" for k, v in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)
        debug_logger = logging.getLogger(f"{func.__module__}")
        debug_logger.debug(f">>> {func.__qualname__}({signature})", stacklevel=2)
        result = func(*args, **kwargs)
        debug_logger.debug(f"<<< {func.__qualname__}: {result!r}", stacklevel=2)
        return result
    return wrapper


def true_false_display(value: bool, use_dash: bool = False) -> SafeString:
    return format_html(
        '{checked_value}',
        checked_value='<i class="text-success bi bi-check-circle-fill"></i>'
        if value else '-' if use_dash else '<i class="text-muted bi bi-circle"></i>'
    )


def info_popover(label_text: str, popover_content: str) -> SafeString:
    return format_html(
        '{label} <span tabindex="0" role="button" class="d-inline-block text-muted ms-1" '
        'data-bs-toggle="popover" data-bs-trigger="hover focus" '
        'data-bs-placement="top" data-bs-content="{content}">'
        '<small><i class="bi bi-info-circle"></i></small></span>',
        label=label_text,
        content=popover_content,
    )
                  