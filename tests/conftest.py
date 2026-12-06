from collections.abc import AsyncGenerator, Iterator

import pytest
import pytest_asyncio
from litestar.testing import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from litestar_template.app import create_app
from litestar_template.db import get_engine


@pytest_asyncio.fixture
async def session() -> AsyncGenerator[AsyncSession, None]:
    """A session bound to an outer transaction that is always rolled back.

    The app's request-scoped sessions join this transaction via
    ``join_transaction_mode="create_savepoint"``, so anything they commit is
    discarded when the test ends.
    """
    factory = async_sessionmaker(
        get_engine(), expire_on_commit=False, join_transaction_mode="create_savepoint"
    )
    async with factory() as outer:
        trans = await outer.begin()
        yield outer
        await trans.rollback()


@pytest.fixture
def client(session: AsyncSession) -> Iterator[TestClient]:
    """TestClient whose DI provides the isolated (rolled-back) session."""
    from litestar.di import Provide

    async def _get_session() -> AsyncGenerator[AsyncSession, None]:
        yield session

    app = create_app(dependencies={"session": Provide(_get_session)})
    with TestClient(app=app) as test_client:
        yield test_client
