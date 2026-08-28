# 🗄️ Database Layer

The `app/db` directory contains the backend's persistence infrastructure. It provides the SQLite connection used by the application and keeps reusable SQL statements separate from repositories and services.

This layer is responsible for database access and transaction handling. It does not contain endpoint behavior or business workflows; those concerns belong to `app/api` and `app/services`.

## 📁 Structure

- `session.py`: defines the SQLite database path and the `get_db` dependency.
- `queries/`: contains named SQL statements grouped by functional area.
- `queries/user_queries.py`: user registration, authentication, profiles, connections, chat, and related user queries.
- `queries/article_queries.py`: article feeds, article details, uploads, interests, comments, and recommendation-related queries.
- `queries/admin_queries.py`: administrator queries.
- `queries/ads_queries.py`: advertisement queries.
- `queries/chat_queries.py`: chat and message queries.
- `core.db`: the SQLite database file used by the running application.
- `queries/test.sql`: a database schema and seed-data script for local setup or testing.

The query modules export SQL constants, which repositories import and execute with parameterized values. This keeps SQL centralized and prevents route handlers from directly managing database statements.

## 🔄 Connection and Transaction Flow

```mermaid
flowchart TD
    Route[API route] --> Dependency[FastAPI dependency]
    Dependency --> Service[Service layer]
    Service --> Repository[Repository]
    Repository --> Query[SQL constant in app/db/queries]
    Repository --> Connection[get_db]
    Connection --> SQLite[(app/db/core.db)]
    SQLite --> Commit{Operation succeeds?}
    Commit -->|Yes| CommitAction[Commit transaction]
    Commit -->|No| Rollback[Rollback transaction]
```

`get_db` is an asynchronous generator dependency:

1. It opens `app/db/core.db` with `aiosqlite`.
2. It configures row access through `aiosqlite.Row`.
3. It yields the connection to the dependency or repository that requested it.
4. It commits after the request completes successfully.
5. It rolls back when an exception occurs, then re-raises the exception.
6. It closes the connection when the context exits.

The database path is currently relative to the process working directory:

```python
DB_PATH = "app/db/core.db"
```

For the expected path to resolve correctly, start the application from the backend project root.

## 🔗 Dependency Injection

Repositories receive the database connection through FastAPI dependency injection. The dependency chain is assembled in `app/dependencies.py`:

```text
get_db
  -> get_user_repo / get_articles_repo / get_connections_repo / ...
  -> get_*_service
  -> API route
```

For example, an article route requests an `ArticlesService`; FastAPI resolves the service, its `ArticleRepository`, and the SQLite connection before calling the route handler. The route therefore does not open connections or construct repositories manually.

## 🧱 Data Model

The schema currently covers:

- `users`, `personal_info`, and `user_picture` for accounts and profiles
- `connections` for the user's professional network
- `chats` and `messages` for conversations
- `uploaded_articles`, `article_categories`, `article_media`, `article_interest`, and `article_comments` for articles
- `interactions` for recommendation-model input
- `uploaded_ads` and `ad_interest` for advertisements

Foreign keys connect records to their owning users, articles, categories, chats, and advertisements. The recommendation system reads interaction data from SQLite and persists learned matrices separately as NumPy files under `app/recommendations`.

## ⚙️ Local Database Setup

The application expects the database file at `app/db/core.db`. The schema reference is in `queries/test.sql` and includes the initial article categories:

```text
Technology, Sports, Business, Health, Design, Art, Science
```

The script is useful for recreating a local database, but it is not a migration system. It begins by dropping tables, so do not run it against a database containing data you need to preserve. Back up `core.db` first and use a dedicated migration strategy for shared or production environments.

After the database exists, start the backend from the project root:

```bash
uvicorn app.main:app --reload
```

The API routes then access the same database through `get_db` and the repository dependency graph.

## 📌 Query and Repository Guidelines

- Keep SQL statements in the appropriate module under `queries/`.
- Use parameterized SQL values rather than string interpolation.
- Keep database execution in repositories or persistence services, not in API routes.
- Let repository-level database errors be translated into application exceptions at the service or API boundary.
- Preserve transaction behavior: successful requests commit and failed requests roll back.
- Update the schema documentation when adding or changing tables, indexes, or relationships.
