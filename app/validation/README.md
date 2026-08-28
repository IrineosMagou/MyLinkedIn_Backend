# ✅ Validation

The `app/validation` directory contains reusable checks for authentication data, access tokens, and uploaded images. It protects the boundary between client input and the service layer.

## 📁 Structure

- `token_val.py`: creates and decodes JWT access tokens, defines the OAuth2 bearer scheme, loads the current user, and checks authorization scopes.
- `passwd_hash.py`: hashes passwords with bcrypt and verifies login or credential-update passwords.
- `picture_validation.py`: reads uploaded bytes and verifies that they are a valid image using Pillow.

## 🔐 Tokens

After registration or sign-in, the service issues a signed JWT access token. The token contains the user's ID in `sub`, authorization scopes, and an expiration time. The client sends it with protected HTTP requests:

```http
Authorization: Bearer <access-token>
```

FastAPI's `get_current_user` dependency then:

1. Extracts and decodes the token.
2. Confirms that it contains a user ID.
3. Looks up that user in SQLite.
4. Checks that the token contains any scopes required by the route.
5. Returns the authenticated user context to the handler.

The `admin` scope protects administrator routes, while the `user` scope represents normal authenticated access. The chat WebSocket validates its token through a dedicated WebSocket helper.

Tokens provide stateless proof of identity between requests; they do not replace the user lookup or authorization checks performed by the application.

## 🛡️ Other Validation

Passwords are never intended to be stored as plaintext. `get_psswd_hash` creates a bcrypt hash, and `verify_psswd` compares a supplied password with its stored hash.

`validate_image` checks uploaded bytes with Pillow before profile-picture storage. Invalid image data raises the application-specific `InvalidPictureData` exception.
