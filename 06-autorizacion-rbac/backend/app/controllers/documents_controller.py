from fastapi import APIRouter, Depends, HTTPException, status

from app import storage
from app.dependencies import get_current_user, require_role, require_scope
from app.models import DocumentCreate, DocumentRead, DocumentUpdate, Role, User

router = APIRouter(prefix="/api", tags=["3 · Documentos"])


# Crear documento

@router.post(
    "/documents",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_document(
    body: DocumentCreate,
    current_user: User = Depends(require_scope("write")),
):
    return storage.create_document(
        owner=current_user,
        body=body,
    )


# Listar documentos

@router.get("/documents", response_model=list[DocumentRead])
def list_documents(
    current_user: User = Depends(get_current_user),
):
    return storage.list_documents(
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
    )


# Consultar documento

@router.get("/documents/{doc_id}", response_model=DocumentRead)
def get_document(
    doc_id: int,
    current_user: User = Depends(get_current_user),
):
    doc = storage.get_document(doc_id)

    if doc is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado",
        )

    if doc.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=403,
            detail="No podés acceder a documentos de otra empresa",
        )

    if doc.visibility == "public":
        return doc

    if doc.owner_id != current_user.id and current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="No podés acceder a este documento privado",
        )

    return doc


# Editar documento

@router.patch("/documents/{doc_id}", response_model=DocumentRead)
def update_document(
    doc_id: int,
    body: DocumentUpdate,
    current_user: User = Depends(require_scope("write")),
):
    doc = storage.get_document(doc_id)

    if doc is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado",
        )

    if doc.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=403,
            detail="No podés editar documentos de otra empresa",
        )

    if doc.owner_id != current_user.id and current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="No podés editar este documento",
        )

    return storage.update_document(doc_id, body)


# Eliminar documento

@router.delete(
    "/documents/{doc_id}",
    response_model=DocumentRead,
    dependencies=[Depends(require_scope("write"))],
)
def delete_document(
    doc_id: int,
    current_user: User = Depends(require_role(Role.ADMIN)),
):
    doc = storage.get_document(doc_id)

    if doc is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado",
        )

    if doc.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=403,
            detail="No podés borrar documentos de otra empresa",
        )

    return storage.delete_document(doc_id)


# Publicar documento

@router.post(
    "/documents/{doc_id}/publish",
    response_model=DocumentRead,
)
def publish_document(
    doc_id: int,
    current_user: User = Depends(require_scope("write")),
):
    doc = storage.get_document(doc_id)

    if doc is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado",
        )

    if doc.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=403,
            detail="No podés publicar documentos de otra empresa",
        )

    if doc.owner_id != current_user.id and current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="No podés publicar este documento",
        )

    return storage.set_document_published(doc_id, True)