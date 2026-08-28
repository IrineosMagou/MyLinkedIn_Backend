# 📐 Schemas

The `app/schemas` directory defines the API-facing data contracts. These Pydantic models validate incoming requests and describe the data returned by FastAPI endpoints.

## 📁 Structure

- `user_schemas.py`: registration, authentication, profile, account, search, article, and chat contracts.
- `article_schemas.py`: article upload, response, interest, comment, and full-article contracts.
- `ads_schemas.py`: advertisement-related contracts.
- `admin_schemas.py`: administrator response contracts.
- `utils.py`: dynamically collects and re-exports public schema symbols.
- `still_no_use_schemas.py`: currently unused or experimental schemas.

Schemas are separate from `app/models`, which contains internal dataclasses used by services and repositories. A route validates client input with a schema, converts it when needed into an internal model, and serializes the service result through an API schema.

```text
Client request
  -> Pydantic schema validation
  -> Service / domain model
  -> Service result
  -> Response schema
  -> Client response
```

FastAPI also uses schema helpers such as `as_form` to bind `multipart/form-data` fields, including user registration and article uploads. Invalid data is rejected at the API boundary before it reaches the service or database layers.
