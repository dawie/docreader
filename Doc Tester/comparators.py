import re
from datetime import datetime
from typing import Any, Dict, Union, Tuple, Optional
from rapidfuzz import fuzz

class ComparisonResult:
    def __init__(self, match: bool, score: float, expected: Any, actual: Any, message: str = ""):
        self.match = match
        self.score = score
        self.expected = expected
        self.actual = actual
        self.message = message

    def __repr__(self):
        return f"Match: {self.match} (Score: {self.score:.1f}%) | Exp: {self.expected} | Act: {self.actual}"

class Comparator:
    def __init__(self):
        pass

    def clean_currency(self, value: str) -> float:
        """Remove symbols and parse float."""
        if isinstance(value, (int, float)):
            return float(value)
        # Remove currency symbols, commas, and whitespace
        cleaned = re.sub(r'[^\d.-]', '', str(value))
        try:
            return float(cleaned)
        except ValueError:
            return None

    def parse_date(self, value: str) -> Optional[datetime]:
        """Try to parse date from string."""
        if isinstance(value, datetime):
            return value
        # Simple parser for common formats (can be expanded)
        formats = [
            '%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', 
            '%d-%m-%Y', '%Y/%m/%d', '%d %b %Y'
        ]
        for fmt in formats:
            try:
                return datetime.strptime(str(value), fmt)
            except ValueError:
                continue
        return None

    def compare(self, expected: Any, actual: Any, field_type: str = 'auto') -> ComparisonResult:
        """
        Compare two values.
        field_type: 'string', 'date', 'currency', 'auto'
        """
        if expected is None and actual is None:
            return ComparisonResult(True, 100.0, expected, actual)
        
        if expected is None or actual is None:
            return ComparisonResult(False, 0.0, expected, actual, "One value is None")

        # Normalize strings
        str_exp = str(expected).strip()
        str_act = str(actual).strip()
        
        # Exact match check
        if str_exp == str_act:
            return ComparisonResult(True, 100.0, expected, actual, "Exact Match")

        # Currency Comparison
        if field_type == 'currency' or (field_type == 'auto' and '$' in str_exp):
            val_exp = self.clean_currency(expected)
            val_act = self.clean_currency(actual)
            if val_exp is not None and val_act is not None:
                # Tolerance of 0.01
                if abs(val_exp - val_act) < 0.01:
                    return ComparisonResult(True, 100.0, expected, actual, "Currency Match")
                else:
                    return ComparisonResult(False, 0.0, expected, actual, f"Diff: {abs(val_exp - val_act)}")

        # Date Comparison
        if field_type == 'date' or (field_type == 'auto' and re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', str_exp)):
            date_exp = self.parse_date(expected)
            date_act = self.parse_date(actual)
            if date_exp and date_act:
                if date_exp.date() == date_act.date():
                    return ComparisonResult(True, 100.0, expected, actual, "Date Match")
                else:
                    days_diff = abs((date_exp - date_act).days)
                    return ComparisonResult(False, max(0, 100 - days_diff), expected, actual, f"{days_diff} days difference")

        # Fuzzy String Comparison
        score = fuzz.ratio(str_exp.lower(), str_act.lower())
        is_match = score >= 90  # Default threshold
        
        return ComparisonResult(is_match, score, expected, actual, "Fuzzy Match")

