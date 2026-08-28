# 🧱 Models

The `app/models` directory contains internal domain models used by services and repositories. These models are implemented mainly as Python `dataclass` objects and describe the data the application needs while executing business operations.

They are intentionally separate from `app/schemas`, which defines the API-facing request and response contracts handled by FastAPI and Pydantic.

## 📁 Structure

- `user_models.py`: registration, authentication, and personal-information models.
- `user_credentials_models.py`: password and email update models.
- `articles_models.py`: article upload, feed, detail, and query-result models.
- `connections_models.py`: connection request and response models.
- `user_search_models.py`: user search, profile-view, and connection-status models.

## 🔄 Data Flow

```text
API request
  -> app/schemas (validation)
  -> app/models (internal service data)
  -> app/services (business logic)
  -> repositories / database
  -> app/models (query result)
  -> API response schema
```

Models help keep service logic independent from HTTP details and database row formats. For example, a registration schema is converted into a `UserRegistrationModel` before it is passed to the user service and repository.
