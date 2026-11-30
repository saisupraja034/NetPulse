from threading import RLock

from fastapi import APIRouter, HTTPException, Response, status

from app.schemas import Item, ItemCreate

router = APIRouter(prefix="/items", tags=["items"])
_items: dict[int, Item] = {}
_next_id = 1
_lock = RLock()


def reset_items() -> None:
    global _next_id
    with _lock:
        _items.clear()
        _next_id = 1


@router.get("", response_model=list[Item])
def list_items() -> list[Item]:
    with _lock:
        return list(_items.values())


@router.post("", response_model=Item, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate) -> Item:
    global _next_id
    with _lock:
        item = Item(id=_next_id, **payload.model_dump())
        _items[item.id] = item
        _next_id += 1
        return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int) -> Response:
    with _lock:
        if item_id not in _items:
            raise HTTPException(status_code=404, detail="Item not found")
        del _items[item_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)