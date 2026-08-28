# 🗃️ Repositories

The `app/repositories` directory contains the data-access layer of the backend. In the MVC-inspired architecture, repositories sit between the service layer and the database: services express business operations, while repositories perform the required persistence queries.

Repositories keep API routes and services independent from SQLite details. They receive a database connection through FastAPI dependency injection, execute SQL from `app/db/queries`, and convert database rows into domain models from `app/models`.

## 📁 Structure

- `user_credentials_repository.py`: account creation, authentication data, password/email updates, and profile-picture records.
- `articles_repository.py`: article feeds, article details, categories, uploads, and media metadata.
- `connections_repository.py`: connection requests, responses, existence checks, and connection lists.
- `user_info_repository.py`: personal-information creation, retrieval, and updates.
- `user_search_repository.py`: user search, profile views, and connection-status checks.

## 🛠️ Technologies and Flow

- **Python** classes organize repository operations.
- **SQLite** provides relational persistence.
- **aiosqlite** supports asynchronous database operations in async workflows.
- **sqlite3** is used by some synchronous repository methods.
- **Parameterized SQL** is stored in `app/db/queries` and executed with values supplied separately.
- **Dataclasses** from `app/models` represent mapped results and service input.
- **Python logging** records database failures.
- **Custom exceptions** convert driver errors into the shared `DatabaseError` type.

```text
API route
  -> Service
  -> Repository
  -> SQL query + SQLite connection
  -> Domain model
  -> Service
  -> API response
```

A repository should focus on persistence: executing queries, mapping rows, and translating database errors. Validation, authorization, and business decisions belong in the API, validation, and service layers.
