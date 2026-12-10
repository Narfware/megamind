import argparse
from datetime import datetime, timedelta


def utc_day(text: str) -> datetime:
    """Fecha ISO en UTC, sin zona: AAAA-MM-DD, o con Z / +00:00. Devuelve naive."""
    try:
        moment = datetime.fromisoformat(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"fecha no válida {text!r}, usa AAAA-MM-DD"
        ) from error
    if moment.utcoffset() not in (None, timedelta(0)):
        raise argparse.ArgumentTypeError(
            f"{text!r} no está en UTC: usa AAAA-MM-DD o termina en Z"
        )
    return moment.replace(tzinfo=None)
