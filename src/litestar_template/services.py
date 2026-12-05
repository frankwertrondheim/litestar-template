from litestar.exceptions import NotFoundException

from .controllers.models import Item, ItemCreate


class ItemService:
    """In-memory item store. Swap for a database-backed implementation later."""

    def __init__(self) -> None:
        self._items: dict[int, Item] = {}
        self._next_id = 1

    def list(self) -> list[Item]:
        return list(self._items.values())

    def get(self, item_id: int) -> Item:
        try:
            return self._items[item_id]
        except KeyError:
            raise NotFoundException(f"Item {item_id} not found") from None

    def create(self, data: ItemCreate) -> Item:
        item = Item(id=self._next_id, name=data.name, description=data.description)
        self._items[item.id] = item
        self._next_id += 1
        return item

    def delete(self, item_id: int) -> None:
        self.get(item_id)
        del self._items[item_id]


_item_service: ItemService | None = None


def provide_item_service() -> ItemService:
    """Dependency provider for the item service (singleton)."""
    global _item_service
    if _item_service is None:
        _item_service = ItemService()
    return _item_service