from datetime import datetime


class InsufficientCandles(Exception):
    def __init__(self, required: int, received: int) -> None:
        self.required = required
        self.received = received
        super().__init__(f"Se necesitan al menos {required} velas y hay {received}")


class SegmentTooShort(Exception):
    def __init__(self, segment: str, required: int, received: int) -> None:
        super().__init__(
            f"El tramo de {segment} tiene {received} velas "
            f"y necesita al menos {required}"
        )


class InvalidCandle(Exception):
    pass


class UnorderedCandles(Exception):
    pass


class NoCandlesFound(Exception):
    pass


class ExchangeUnavailable(Exception):
    pass


class CandleGaps(Exception):
    def __init__(self, gaps: list[tuple[datetime, datetime]]) -> None:
        described = ", ".join(
            f"{before.isoformat()} -> {after.isoformat()}" for before, after in gaps
        )
        super().__init__(f"Hay huecos en las velas: {described}")
