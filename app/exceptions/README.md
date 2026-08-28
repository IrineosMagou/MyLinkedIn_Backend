# ⚠️ Exceptions

The `app/exceptions` directory defines application-specific exceptions used to communicate expected failures between repositories, services, and API routes.

## 📁 Structure

- `exceptions.py`: general domain errors, including database, profile-picture, user-information, search, connection, and token errors.
- `credentials_exceptions.py`: authentication and account-credential errors, including invalid login data, duplicate emails, and registration or credential-update failures.
- `__init__.py`: package marker.

Both modules use `AppException` as the common base class, allowing callers to distinguish expected application failures from unrelated Python errors.

## 🔄 Error Flow

```mermaid
flowchart LR
    Database[(Database or external operation)] --> Repository
    Repository -->|DatabaseError| Service
    Service -->|Domain exception| Route[API route]
    Route -->|HTTPException| Client
```

Repositories translate database failures into `DatabaseError`. Services catch those lower-level errors and raise a more meaningful domain exception. API routes catch domain exceptions and return an appropriate HTTP status code and message.

Example categories include:

- Authentication: `InvalidUsernameError`, `InvalidPasswordError`, `TokenCreationError`
- Registration: `EmailAlreadyExists`, `RegisterUserError`, `ProfilePictureSaveError`
- Data access: `DatabaseError`, `InternalError`, `FetchUserInfoError`
- Network and search: `ConnectionExistsError`, `InvalidUserConnectionRequest`, `NoSearchResult`

This separation keeps persistence details out of the API and gives clients stable, user-facing error responses. Unexpected errors should continue to propagate for centralized handling and debugging rather than being silently swallowed.
