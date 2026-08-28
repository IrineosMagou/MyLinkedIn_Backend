
class AppException(Exception):
    """Base class for domain exceptions."""
    pass

class InvalidUsernameError(AppException):
    """Raised when user provides wrong username/mail to sign in"""
    pass

class InvalidPasswordError(AppException):
    """Raised when user provides wrong password to sign in"""
    pass

class EmailAlreadyExists(AppException):
    """Raised when attempting to create a user with an existing email."""
    pass

class PasswordUpdateError(AppException):
    """Raised when can't update user's password."""
    pass

class EmailUpdateError(AppException):
    """Raised when when can't update user's email."""
    pass

class WrongEmailError(AppException):
    """Raised when the user provides wrong email."""
    pass

class RegisterUserError(AppException):
    """Raised when user registration fails."""
    pass

class LogInUserError(AppException):
    """Raised when user log-in fails."""
    pass