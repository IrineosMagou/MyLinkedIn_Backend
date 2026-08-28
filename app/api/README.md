# 🌐 API Layer

The `app/api` directory contains the application's HTTP and WebSocket interface. In an MVC-inspired architecture, these modules act as the controller layer: they receive client requests, validate and bind input, call the appropriate service, and translate the result into an HTTP or WebSocket response.

Business rules and database operations belong in the service, repository, and query layers. Route handlers should primarily coordinate those layers and handle API-specific concerns such as status codes, authentication dependencies, and request/response formats.

## 📁 Structure

- `router.py`: creates the root `APIRouter` and includes all domain routers.
- `login_registration_routes.py`: registration, sign-in, and profile-picture upload under `/users`.
- `articles_routes.py`: article feeds, publishing, interests, comments, and user articles under `/articles`.
- `connections_routes.py`: user search, profile views, connections, and connection requests under `/network`.
- `ads_routes.py`: advertisement operations under `/ads`.
- `user_information_routes.py`: personal information and credential updates under `/account_setting`.
- `admins_routes.py`: administrator-only operations under `/admin`.
- `chat_routes.py`: chat history endpoints and the WebSocket endpoint under `/chat`.

The application imports the aggregate router in `app/main.py` and includes it with `app.include_router(api_router)`. Each domain router defines its own URL prefix and OpenAPI tag.

## 🔄 Request Flow

```mermaid
flowchart LR
    Client --> Main[app/main.py]
    Main --> Root[app/api/router.py]
    Root --> Domain[Domain route module]
    Domain --> Input[Schema or form validation]
    Domain --> Dependencies[FastAPI dependencies]
    Dependencies --> Service[Service layer]
    Service --> Repository[Repository or query layer]
    Repository --> Database[(SQLite)]
    Service --> Domain
    Domain --> Client
```

A typical request follows this sequence:

1. `app/main.py` receives the request and forwards it to the aggregate API router.
2. `router.py` selects a domain router based on the URL prefix and HTTP method.
3. FastAPI binds path, query, form, file, or JSON data to the handler's parameters.
4. FastAPI resolves declared dependencies before the handler runs.
5. The handler calls a service and converts the outcome into a response or `HTTPException`.
6. FastAPI serializes the response and returns it to the client.

## 🔗 Dependency Injection

FastAPI dependency injection is used to keep route handlers connected to the correct application components without constructing everything manually inside each endpoint.

Common dependencies include:

- `Depends(get_*_service)`: creates a domain service with its repository.
- `Depends(get_db)` or the project's database connection dependency: provides a SQLite connection for repository operations.
- `Depends(get_current_user)`: extracts the OAuth2 bearer token, validates the JWT, loads the user, and checks required scopes.
- `Security(get_current_user, scopes=["admin"])`: protects administrator endpoints with an explicit authorization scope.
- `Depends(UserRegistrationSchema.as_form)`: binds multipart form fields to the registration schema.

For example, a protected article endpoint can receive the current user and article service through its signature:

```python
@router.get("/grid")
async def view_articles(
    current_user: CurrentUser,
    article_service: ArticlesService = Depends(get_articles_service),
):
    return article_service.get_user_feed_articles(current_user["user"])
```

The route does not create the repository, open the database connection, or decode the token itself. Those responsibilities are resolved by the dependency graph before the handler executes.

## 🔐 Authentication

Most user-facing endpoints use the `CurrentUser` dependency, which is an annotated form of `Depends(get_current_user)`. Clients authenticate with the bearer token returned by `/users/register_user` or `/users/token`:

```http
Authorization: Bearer <access-token>
```

Administrator routes additionally request the `admin` scope through FastAPI's `Security` dependency. The chat WebSocket uses the token supplied in its connection query parameters and validates it before accepting the connection.

## 🧭 Exploring the API

After starting the backend, open `http://127.0.0.1:8000/docs` to use FastAPI's Swagger UI. It lists the routers and endpoint contracts, supports **Try it out** for sending requests, and supports **Authorize** for applying a bearer token to protected endpoints.
