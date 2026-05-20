"""Decorator for standardized boto ClientError handling."""

import asyncio
import functools
import logging
from typing import Optional

from botocore.exceptions import ClientError


def handle_boto_errors(message: str, log_level: int = logging.ERROR):
    """Catch ClientError, log it with *message*, and re-raise.

    Usage::

        @handle_boto_errors("Failed to create memory")
        def create_memory(self, ...):
            ...

        @handle_boto_errors("Resource not found", log_level=logging.WARNING)
        def get_resource(self, ...):
            ...
    """

    def decorator(func):
        logger = logging.getLogger(func.__module__)

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except ClientError as e:
                logger.log(log_level, "%s: %s", message, e)
                raise

        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except ClientError as e:
                logger.log(log_level, "%s: %s", message, e)
                raise

        return async_wrapper if asyncio.iscoroutinefunction(func) else wrapper

    return decorator
