"""Test double for the unconditional @sudo decorator used by load modules."""
from functools import wraps

from Config import cfgget


class AuthRequired(Exception):
    pass


def sudo(function):
    @wraps(function)
    def checked(*args, pwd=None, **kwargs):
        if pwd is None or pwd != cfgget('appwd'):
            raise AuthRequired
        return function(*args, **kwargs)

    return checked
