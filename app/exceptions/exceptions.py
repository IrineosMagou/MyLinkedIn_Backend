
class AppException(Exception):
    """Base class for domain exceptions."""
    pass

class ProfilePictureSaveError(AppException):
    """Raised when saving a user profile picture fails."""
    pass

class DatabaseError(AppException):
    """Raised when SQLite3 querries fail."""
    pass

class TokenCreationError(AppException):
    """Raised when JWT cannot be created/issued."""
    pass

class UserInfoSaveError(AppException):
    """Raised when saving user's info fails."""
    pass

class FetchUserInfoError(AppException):
    """Raised when fetching user info fails."""
    pass

class SearchForUsersFailed(AppException):
    "Raise when searching users fails."
    pass

class NoSearchResult(AppException):
    """Raise when Search finds nothing."""
    pass

class InternalError(AppException):
    """Raised when Service Receives Database Error."""
    pass

class InvalidUserConnectionRequest(AppException):
    """Raised when a user sends a connection requuest to itself."""
    pass

class ConnectionExistsError(AppException):
    """Raised when a user request a connection to an existing one."""
    pass

class NoUserinformationError(AppException):
    """Raised When the user has never inserted personal info."""
    pass

class NoUserConnections(AppException):
    """Raised when the user has no connections."""
    pass

class InvalidPictureData(AppException):
    """Raised when the received bytes are not a picture."""
    pass
