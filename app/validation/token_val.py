from fastapi.security import OAuth2PasswordBearer , SecurityScopes
from fastapi import Depends , HTTPException , status 
from datetime import datetime, timedelta
from jose import JWTError, jwt
from typing import Annotated
from app.schemas.user_schemas import *
from app.dependencies import *
from app.db.queries.user_queries import *
from app.exceptions.exceptions import TokenCreationError


# Create a custom security scheme
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl= "/users/token" , scopes = {
        "admin": "Full access to admin-level resources",
        "user": "Read-only access to user-level resources",
    } )


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    try:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now() + expires_delta
        else:
            expire = datetime.now() + timedelta(minutes=150)  # Default to 150 minutes
        to_encode.update({"exp": expire})  # Add expiration to token
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        
    except Exception as e:
            raise TokenCreationError("Failed to create access token") from e
    
    return encoded_jwt



def decode_token(token: str) -> TokenDataSchema:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        user_id = payload.get("sub")
        if user_id is None:
            raise ValueError("Missing subject")

        return TokenDataSchema(
            id=int(user_id),
            scopes=payload.get("scopes", []),
        )

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
def get_user_by_id(conn, user_id: int):
    with conn:
        user = conn.execute(
            AUTHORIZE_TOKEN_QUERY,
            (user_id,),
        ).fetchone()

    return user


async def get_current_user(
    security_scopes: SecurityScopes,
    token: Annotated[str, Depends(oauth2_scheme)],
    conn=Depends(establish_conn),
):
    token_data = decode_token(token)

    user = get_user_by_id(conn, token_data.id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Scope validation
    if not set(security_scopes.scopes).issubset(token_data.scopes):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not enough permissions",
            headers={
                "WWW-Authenticate": f'Bearer scope="{security_scopes.scope_str}"'
            },
        )

    return {
        "user": user[0],
        "is_admin": "admin" in token_data.scopes,
    }



async def get_current_active_user(current_user: Annotated[str, Depends(get_current_user)]):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def get_current_user_ws(token: Annotated[str, Depends(oauth2_scheme)], conn = Depends(establish_conn)):
    credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        print('Decoding JWT token...')
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
        if user_id is None:
            raise credentials_exception
        token_data = TokenDataSchema(id=user_id)
    except JWTError as e:
        print(f"JWT decoding error: {e}")
        raise credentials_exception

    try:
        with conn:
            user = conn.execute(AUTHORIZE_TOKEN_QUERY, (token_data.id,)).fetchone()
            print(f'THIS IS THE USER AUTH {user}')
        if user is None:
            raise credentials_exception
    except Exception as e:
        print(f"Database query error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

    return user[0]