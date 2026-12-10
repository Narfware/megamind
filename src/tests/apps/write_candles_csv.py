from pathlib import Path

from megamind.domain.candle import Candles


def write_candles_csv(path: Path, candles: Candles) -> Path:
    rows = ["timestamp,open,high,low,close,volume"]
    rows += [
        f"{c.timestamp.isoformat()},{c.open},{c.high},{c.low},{c.close},{c.volume}"
        for c in candles
    ]
    path.write_text("\n".join(rows))
    return path
