"""
Controller de USUARIOS — gestión de usuarios y roles.

Reglas de autorización:
- Solo los administradores pueden gestionar usuarios.
- Cada administrador puede acceder únicamente a los usuarios de su empresa.
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app import storage
from app.dependencies import require_role
from app.models import Role, RoleChange, User, UserRead

router = APIRouter(prefix="/api", tags=["2 · Usuarios (admin)"])


# 1. LISTAR USUARIOS
@router.get("/users", response_model=list[UserRead])
def list_users(
    current_user: User = Depends(require_role(Role.ADMIN)),
):
    # Solo permite listar usuarios de la empresa del administrador.
    return storage.list_users(tenant_id=current_user.tenant_id)


# 2. CONSULTAR UN USUARIO POR ID
@router.get("/users/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    current_user: User = Depends(require_role(Role.ADMIN)),
):
    # Buscar el usuario por su ID.
    user = storage.get_user_by_id(user_id)

    # Verificar si el usuario existe.
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    # Verificar que pertenezca a la misma empresa.
    if user.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No podés consultar usuarios de otra empresa"
        )

    return user


# 3. CAMBIAR EL ROL DE UN USUARIO
@router.patch("/users/{user_id}/role", response_model=UserRead)
def change_role(
    user_id: int,
    body: RoleChange,
    current_user: User = Depends(require_role(Role.ADMIN)),
):
    # Buscar el usuario cuyo rol queremos modificar.
    user = storage.get_user_by_id(user_id)

    # Verificar si existe.
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    # Verificar que pertenezca a nuestra empresa.
    if user.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No podés modificar usuarios de otra empresa"
        )

    # Actualizar el rol solamente si pasó todas las verificaciones.
    updated = storage.set_user_role(user_id, body.role)

    return updated