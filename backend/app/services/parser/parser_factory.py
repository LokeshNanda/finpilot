"""
Parser factory - auto-detects bank from PDF and returns appropriate parser.
"""

import pdfplumber

from app.core.exceptions import ParserError, UnsupportedBankError
from app.services.parser.base_parser import BaseBankParser
from app.services.parser.hdfc_cc_parser import HDFCCreditCardParser
from app.services.parser.hdfc_parser import HDFCParser

# Credit card before bank account (more specific detection)
PARSERS: list[BaseBankParser] = [HDFCCreditCardParser(), HDFCParser()]

# pdfminer raises this when PDF is password-protected
try:
    from pdfminer.pdfdocument import PDFPasswordIncorrect
except ImportError:
    PDFPasswordIncorrect = type("PDFPasswordIncorrect", (Exception,), {})


def get_parser(filepath: str, password: str | None = None) -> BaseBankParser:
    """
    Auto-detect bank from PDF and return appropriate parser.

    Reads first 2 pages for bank identification.
    Raises UnsupportedBankError if bank cannot be identified.
    """
    try:
        with pdfplumber.open(filepath, password=password) as pdf:
            text = " ".join(
                (page.extract_text() or "") for page in pdf.pages[:2]
            ).upper()
    except PDFPasswordIncorrect:
        raise ParserError(
            "This PDF is password-protected. HDFC statements often use your DOB as "
            "DDMMYYYY (e.g. 15031985 for 15-Mar-1985). Enter the password and try again."
        ) from None
    except Exception as e:
        err_msg = str(e).lower()
        if "password" in err_msg or "encrypted" in err_msg:
            raise ParserError(
                "This PDF is password-protected. Please provide the password "
                "(often DOB as DDMMYYYY for HDFC statements)."
            ) from e
        raise ParserError(f"Cannot open PDF: {e}") from e

    for parser in PARSERS:
        if parser.can_parse(text):
            return parser

    supported = [p.bank_name for p in PARSERS]
    raise UnsupportedBankError(
        f"Could not identify bank. Supported banks: {supported}"
    )
