

class _Field:  # lightweight stub for type-checking
    def __init__(self, *args: object, **kwargs: object) -> None:  # pragma: no cover
        pass


Char = _Field
Many2one = _Field
Float = _Field
Date = _Field
Selection = _Field


__all__ = ["Char", "Many2one", "Float", "Date", "Selection"]
