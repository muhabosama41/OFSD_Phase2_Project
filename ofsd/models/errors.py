class ValidationError(Exception):
    """Raised when data breaks a business rule; carries a list of messages."""

    def __init__(self, errors):
        errors = [errors] if isinstance(errors, str) else list(errors)
        super().__init__("; ".join(errors))
        self.errors = errors
