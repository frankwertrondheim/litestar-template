from typing import Annotated

from litestar import Controller, delete, get, post
from litestar.di import Provide
from litestar.params import Dependency, PathParameter

from litestar_template.services import ItemService, provide_item_service

from .models import Item, ItemCreate


class ItemController(Controller):
    path = "/items"
    dependencies = {"service": Provide(provide_item_service, sync_to_thread=False)}

    @get()
    async def list_items(
        self, service: Annotated[ItemService, Dependency]
    ) -> list[Item]:
        return service.list()

    @get("/{item_id:int}")
    async def get_item(
        self,
        item_id: Annotated[int, PathParameter(description="Item ID")],
        service: Annotated[ItemService, Dependency],
    ) -> Item:
        return service.get(item_id)

    @post(status_code=201)
    async def create_item(
        self,
        data: ItemCreate,
        service: Annotated[ItemService, Dependency],
    ) -> Item:
        return service.create(data)

    @delete("/{item_id:int}", status_code=204)
    async def delete_item(
        self,
        item_id: Annotated[int, PathParameter(description="Item ID")],
        service: Annotated[ItemService, Dependency],
    ) -> None:
        service.delete(item_id)