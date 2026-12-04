from __future__ import annotations
from fastapi import APIRouter, Depends, Response
from app.api.deps import get_current_user_id, get_favorite_repo, get_property_repo
from app.core.exceptions import not_found
from app.repositories.base import FavoriteRepository, PropertyRepository

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=list[int])
def list_favorites(
    me: int = Depends(get_current_user_id),
    repo: FavoriteRepository = Depends(get_favorite_repo),
) -> list[int]:
    """IDs de las propiedades favoritas del usuario autenticado, en orden de agregado."""
    return repo.get_ids(me)


@router.put("/{property_id}", status_code=204)
def add_favorite(
    property_id: int,
    me: int = Depends(get_current_user_id),
    repo: FavoriteRepository = Depends(get_favorite_repo),
    props: PropertyRepository = Depends(get_property_repo),
) -> Response:
    if props.get_by_id(property_id) is None:
        raise not_found("Property", property_id)
    repo.add(me, property_id)
    return Response(status_code=204)


@router.delete("/{property_id}", status_code=204)
def remove_favorite(
    property_id: int,
    me: int = Depends(get_current_user_id),
    repo: FavoriteRepository = Depends(get_favorite_repo),
) -> Response:
    repo.remove(me, property_id)
    return Response(status_code=204)
