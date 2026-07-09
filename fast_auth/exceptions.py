class FastAuthError(Exception):
    pass


class AuthenticationError(FastAuthError):
    pass


class AuthorizationError(FastAuthError):
    pass
