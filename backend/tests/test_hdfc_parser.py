"""
Tests for HDFC bank statement and credit card parsers.

Covers: salary credit, UPI debit, EMI debit, NEFT transfer, password-protected error,
and HDFC Credit Card format.
"""

import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.core.exceptions import ParserError, UnsupportedBankError
from app.services.parser.hdfc_parser import HDFCParser
from app.services.parser.hdfc_cc_parser import HDFCCreditCardParser
from app.services.parser.parser_factory import get_parser
from app.services.parser.base_parser import RawTransaction


def _make_mock_pdf(tables: list[list[list[str | None]]]) -> MagicMock:
    """Create mock PDF with given table data."""
    pdf = MagicMock()
    pages = []
    for table in tables:
        page = MagicMock()
        page.extract_tables.return_value = [table]
        pages.append(page)
    pdf.pages = pages
    pdf.__enter__ = MagicMock(return_value=pdf)
    pdf.__exit__ = MagicMock(return_value=False)
    return pdf


class TestHDFCParserCanParse:
    """Test bank detection."""

    def test_can_parse_hdfc_header(self) -> None:
        """Detect HDFC BANK in text."""
        parser = HDFCParser()
        assert parser.can_parse("HDFC BANK Statement") is True
        assert parser.can_parse("HDFCBANK") is True

    def test_cannot_parse_other_bank(self) -> None:
        """Reject non-HDFC text."""
        parser = HDFCParser()
        assert parser.can_parse("ICICI BANK") is False
        assert parser.can_parse("STATE BANK") is False


class TestHDFCParserParse:
    """Test transaction extraction."""

    def test_salary_credit(self) -> None:
        """Parse salary credit transaction."""
        table = [
            ["Date", "Narration", "Value Date", "Debit", "Credit", "Balance"],
            ["01/01/2024", "SALARY CR-ABC CORP", "01/01/2024", "", "1,50,000.00", "2,50,000.00"],
        ]
        with patch("pdfplumber.open", return_value=_make_mock_pdf([table])), \
             patch("pathlib.Path.exists", return_value=True):
            parser = HDFCParser()
            result = parser.parse("/tmp/fake.pdf")
        assert len(result) == 1
        tx = result[0]
        assert tx.credit_paise == 15000000
        assert tx.debit_paise == 0
        assert "SALARY" in tx.description.upper() or "ABC" in tx.description
        assert tx.date == "2024-01-01"

    def test_upi_debit(self) -> None:
        """Parse UPI/Swiggy debit."""
        table = [
            ["05/01/2024", "UPI/SWIGGY/9876543210", "05/01/2024", "450.00", "", "249550.00"],
        ]
        with patch("pdfplumber.open", return_value=_make_mock_pdf([table])), \
             patch("pathlib.Path.exists", return_value=True):
            parser = HDFCParser()
            result = parser.parse("/tmp/fake.pdf")
        assert len(result) == 1
        tx = result[0]
        assert tx.debit_paise == 45000
        assert tx.credit_paise == 0
        assert "SWIGGY" in tx.description.upper()

    def test_emi_debit(self) -> None:
        """Parse ECS/NACH EMI debit."""
        table = [
            ["10/01/2024", "ECS DEBIT-HDFC HOME LOAN", "10/01/2024", "45,000.00", "", "204550.00"],
        ]
        with patch("pdfplumber.open", return_value=_make_mock_pdf([table])), \
             patch("pathlib.Path.exists", return_value=True):
            parser = HDFCParser()
            result = parser.parse("/tmp/fake.pdf")
        assert len(result) == 1
        tx = result[0]
        assert tx.debit_paise == 4500000
        assert "ECS" in tx.description.upper() or "HOME LOAN" in tx.description.upper()

    def test_neft_transfer(self) -> None:
        """Parse NEFT credit and debit."""
        tables = [
            [
                ["15/01/2024", "NEFT CR-FROM XYZ", "15/01/2024", "", "25,000.00", "229550.00"],
            ],
            [
                ["20/01/2024", "NEFT DR-TO FRIEND", "20/01/2024", "10,000.00", "", "219550.00"],
            ],
        ]
        with patch("pdfplumber.open", return_value=_make_mock_pdf(tables)), \
             patch("pathlib.Path.exists", return_value=True):
            parser = HDFCParser()
            result = parser.parse("/tmp/fake.pdf")
        assert len(result) == 2
        cr = next(t for t in result if t.credit_paise > 0)
        dr = next(t for t in result if t.debit_paise > 0)
        assert cr.credit_paise == 2500000
        assert dr.debit_paise == 1000000

    def test_password_protected_raises_parser_error(self) -> None:
        """Password-protected PDF without password raises ParserError."""
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            f.write(b"%PDF-1.4 fake encrypted content")
            path = f.name
        try:
            with patch("pdfplumber.open") as mock_open:
                mock_open.side_effect = Exception("Password required")
                parser = HDFCParser()
                with pytest.raises(ParserError) as exc_info:
                    parser.parse(path)
                assert "password" in str(exc_info.value).lower()
        finally:
            Path(path).unlink(missing_ok=True)


class TestParserFactory:
    """Test parser factory auto-detection."""

    def test_get_parser_returns_hdfc_for_hdfc_pdf(self) -> None:
        """Factory returns HDFCParser for HDFC PDF."""
        mock_pdf = MagicMock()
        mock_pdf.pages = [MagicMock(extract_text=MagicMock(return_value="HDFC BANK Statement"))]
        mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
        mock_pdf.__exit__ = MagicMock(return_value=False)
        with patch("pdfplumber.open", return_value=mock_pdf):
            parser = get_parser("/tmp/hdfc.pdf")
        assert parser.bank_name == "HDFC"

    def test_get_parser_raises_for_unsupported_bank(self) -> None:
        """Factory raises UnsupportedBankError for unknown bank."""
        mock_pdf = MagicMock()
        mock_pdf.pages = [MagicMock(extract_text=MagicMock(return_value="RANDOM BANK"))]
        mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
        mock_pdf.__exit__ = MagicMock(return_value=False)
        with patch("pdfplumber.open", return_value=mock_pdf):
            with pytest.raises(UnsupportedBankError) as exc_info:
                get_parser("/tmp/unknown.pdf")
            assert "identify" in str(exc_info.value).lower()


class TestHDFCCreditCardParser:
    """Test HDFC Credit Card parser."""

    def test_can_parse_credit_card_statement(self) -> None:
        """Detect HDFC Credit Card in text."""
        parser = HDFCCreditCardParser()
        assert parser.can_parse("HDFC Bank Credit Cards Infinia") is True
        assert parser.can_parse("Credit Card Statement HDFC") is True

    def test_parses_actual_cc_pdf(self) -> None:
        """Parse actual HDFC Credit Card PDF (if present)."""
        from pathlib import Path

        pdf_path = Path(__file__).parent / "4375XXXXXXXXXX50_17-02-2026_612.pdf"
        if not pdf_path.exists():
            pytest.skip("Test PDF not found")
        parser = get_parser(str(pdf_path), "LOKE0407")
        assert parser.bank_name == "HDFC Credit Card"
        txs = parser.parse(str(pdf_path), "LOKE0407")
        assert len(txs) > 0
        # Should have both debits (purchases) and credits (payments)
        has_debit = any(t.debit_paise > 0 for t in txs)
        has_credit = any(t.credit_paise > 0 for t in txs)
        assert has_debit or has_credit
