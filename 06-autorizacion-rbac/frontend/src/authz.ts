import type { DocumentRead, Role } from "./types";

// Verifica si el token permite operaciones de escritura.
export function scopeAllowsWrite(scope: string | undefined): boolean {
  return scope?.split(" ").includes("write") ?? false;
}

// Solo el administrador puede gestionar usuarios.
export function canManageUsers(role: Role | undefined): boolean {
  return role === "admin";
}

// Solo el administrador puede cambiar roles.
export function canChangeRole(role: Role | undefined): boolean {
  return role === "admin";
}

// Solo el administrador puede eliminar documentos.
export function canDelete(role: Role | undefined): boolean {
  return role === "admin";
}

// Puede editar el propietario o el administrador.
export function canEdit(
  userId: number,
  doc: DocumentRead,
  role: Role | undefined
): boolean {
  return doc.owner_id === userId || role === "admin";
}

// Puede publicar el propietario o el administrador.
export function canPublish(
  userId: number,
  doc: DocumentRead,
  role: Role | undefined
): boolean {
  return doc.owner_id === userId || role === "admin";
}