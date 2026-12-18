"""Small serialisable function to demonstrate importing the wheel on workers."""


def normalize_currency(value: str | None) -> str | None:
    return value.strip().upper() if value is not None else None
