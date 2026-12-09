class InsufficientCandles(Exception):
    def __init__(self, required: int, received: int) -> None:
        super().__init__(f"Se necesitan al menos {required} velas y hay {received}")


class InvalidCandle(Exception):
    pass


class UnorderedCandles(Exception):
    pass
