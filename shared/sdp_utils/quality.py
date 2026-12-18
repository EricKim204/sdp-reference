def required(predicate: str) -> str:
    """Convert SQL UNKNOWN to a failed check, including when routing rejects."""
    return f"COALESCE(({predicate}), FALSE)"
