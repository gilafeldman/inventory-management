import re

EMAIL_PATTERN = r"^[\w.-]+@[\w-]+(\.[\w-]+)+$"


def is_valid_email(email: str) -> bool:
    return re.match(EMAIL_PATTERN, email) is not None
