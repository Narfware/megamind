from collections.abc import Iterator

import pytest

from tests.fake_binance import FakeBinance


@pytest.fixture
def binance() -> Iterator[FakeBinance]:
    server = FakeBinance()
    server.start()
    yield server
    server.stop()
