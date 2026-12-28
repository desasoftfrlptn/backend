from typing import Annotated, Callable

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
from jwt import InvalidTokenError

from app import security, storage
from app.models import Role, User

bearer_scheme = HTTPBearer(auto_error=False)


# 1. Autenticación

def get_current_user(
    request: Request,
    credentials: Annotated[dict | None, Depends(bearer_scheme)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    try:
        payload = security.decode_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (InvalidTokenError, KeyError, ValueError):
        raise credentials_exception

    user = storage.get_user_by_id(user_id)

    if user is None:
        raise credentials_exception

    request.state.token_payload = payload

    return user


# 2. Autorización por rol

def require_role(required: Role) -> Callable:

    def checker(
        current_user: Annotated[User, Depends(get_current_user)],
    ) -> User:

        # Se verifica el rol actual del usuario en la base de datos.
        if current_user.role != required:
            raise HTTPException(
                status_code=403,
                detail="No tenés el rol necesario para esta operación",
            )

        return current_user

    return checker


# 3. Autorización por scope del token

def require_scope(required: str) -> Callable:

    def checker(
        request: Request,
        current_user: Annotated[User, Depends(get_current_user)],
    ) -> User:

        # El scope pertenece al token y no al usuario.
        payload = request.state.token_payload
        token_scope = payload.get("scope", "")

        if required not in token_scope.split():
            raise HTTPException(
                status_code=403,
                detail="El token no tiene el scope necesario para esta operación",
            )

        return current_user

    return checker