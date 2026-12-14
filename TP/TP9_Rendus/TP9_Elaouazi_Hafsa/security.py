
"""Authentification par clé API et gestion des rôles : technicien ou admin."""

import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from maintai.config import get_settings


def require_api_key(x_api_key: str | None = Header(default=None)) -> str:
    """Vérifie la clé API et retourne le rôle correspondant."""
    s = get_settings()

    # Vérifier d'abord la clé administrateur.
    if (
        x_api_key is not None
        and s.admin_key is not None
        and secrets.compare_digest(x_api_key, s.admin_key)
    ):
        return "admin"

    # Vérifier ensuite la clé technicien.
    if s.api_key is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="MAINTAI_API_KEY n'est pas configurée sur le serveur",
        )

    if (
        x_api_key is not None
        and secrets.compare_digest(x_api_key, s.api_key)
    ):
        return "technicien"

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Clé API absente ou invalide",
    )


def require_admin(role: Annotated[str, Depends(require_api_key)]) -> str:
    """Une clé valide ne suffit pas : il faut la clé admin."""
    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès réservé à l'administrateur",
        )

    return role
