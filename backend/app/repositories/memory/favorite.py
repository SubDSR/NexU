from __future__ import annotations


class MemoryFavoriteRepository:
    def __init__(self) -> None:
        self._store: dict[int, list[int]] = {}  # user_id -> property_ids en orden de agregado

    def get_ids(self, user_id: int) -> list[int]:
        return list(self._store.get(user_id, []))

    def add(self, user_id: int, property_id: int) -> None:
        ids = self._store.setdefault(user_id, [])
        if property_id not in ids:
            ids.append(property_id)

    def remove(self, user_id: int, property_id: int) -> None:
        ids = self._store.get(user_id, [])
        if property_id in ids:
            ids.remove(property_id)
