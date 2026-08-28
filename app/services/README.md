# ⚙️ Services

The `app/services` directory contains the application and business-logic layer. In this MVC-inspired architecture, services sit between API controllers and repositories: they coordinate use cases, apply business rules, and return domain results without handling HTTP routing or raw SQL directly.

## 📁 Structure

- `new_user_service.py`: registration, password hashing, and profile-picture handling.
- `sign_in_service.py`: credential verification and JWT scope selection.
- `articles_service.py`: article feeds, uploads, media, and recommendation integration.
- `connections_service.py`: connection requests, responses, and validation.
- `user_search_service.py`: user search and profile-view operations.
- `user_info_service.py`: personal-information operations.
- `credential_updates_service.py`: password and email changes.
- `not_restructured_yet/`: work-in-progress area containing older service implementations from the previous, less clearly structured application design.

The `not_restructured_yet` directory is kept during the transition from the original unclear structure. Its services are gradually being reviewed and moved toward the clearer MVC-inspired separation used by the rest of the application.

## 🛠️ Technologies and Responsibilities

- **Python classes** organize application use cases.
- **FastAPI dependency injection** provides services with repositories and shared resources.
- **Dataclasses** from `app/models` carry internal service data.
- **Repositories** perform database access, while services decide how results are used.
- **`aiofiles` and `pathlib`** support asynchronous and local media-file handling.
- **Passlib/bcrypt and JWT utilities** support authentication workflows.
- **Custom exceptions** translate lower-level failures into meaningful domain errors.

```text
API route / controller
  -> Service / business logic
  -> Repository, validation, or recommendation component
  -> Domain model or result
  -> API response
```

A service may validate a business condition, call multiple repositories, transform database models, manage files, or combine recommendation results with normal feed data. It should remain independent of HTTP status codes and database-specific query details; those concerns belong to the API and repository layers respectively.
