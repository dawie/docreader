"""
Document templates package.
"""
from templates.payslip import PayslipTemplate
from templates.bank_statement import BankStatementTemplate
from templates.id_card import IDCardTemplate
from templates.utility_bill import UtilityBillTemplate
from templates.tax_notice import TaxNoticeTemplate

__all__ = [
    'PayslipTemplate',
    'BankStatementTemplate',
    'IDCardTemplate',
    'UtilityBillTemplate',
    'TaxNoticeTemplate'
]
