"""Decides whether an entered age is blank, not valid or a valid age (API § 3)."""

import re

from voting_check_api.errors import BlankAgeError, NotValidAgeError

LOWEST_VALID_AGE = 1
HIGHEST_VALID_AGE = 120
# ASCII digits only: no sign, no decimal point, no other script's digits (BR-02, BR-04).
_DIGITS_ONLY = re.compile(r"[0-9]+")
# Once leading zeros are dropped, more digits than this can't be within the valid range, so the
# value is refused before it is ever read as a number.
_MAX_SIGNIFICANT_DIGITS = len(str(HIGHEST_VALID_AGE))


def validate_entered_age(entered_age: str | None) -> int:
    
