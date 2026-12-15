class DataError(ValueError):
    """A value in the customer's data can't be cleaned."""


def clean_status(raw: str) -> str:
    status = raw.strip().lower()
    if status not in {"delivered", "cancelled", "returned", "pending"}:
        raise DataError(f"unknown status: {raw!r}")
    return status


print(clean_status(" Delivered "))
try:
    clean_status("refunded")
except DataError as err:
    print("quarantine row:", err)
clean_status("refunded")
