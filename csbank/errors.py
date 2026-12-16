"""Shared exception types. Owner: Task 1 (Project Lead)."""


class CSBankError(Exception):
    """Base class for every expected CSBank error."""


class InvalidAmountError(CSBankError):
    """Amount is missing, not numeric, not positive, or has too many decimals."""


class InvalidAccountDataError(CSBankError):
    """Account holder name or opening data is not valid."""


class AccountNotFoundError(CSBankError):
    """No account exists with the supplied account number."""


class InsufficientFundsError(CSBankError):
    """The account balance is too low for the requested operation."""


class InvalidTransferError(CSBankError):
    """Transfer request is not allowed (e.g. same source and destination)."""


class StorageError(CSBankError):
    """The JSON data file could not be read or written."""

