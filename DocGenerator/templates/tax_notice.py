"""
Tax Assessment Notice document template.
"""
from templates.base import DocumentTemplate, format_currency, format_date
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from datetime import datetime, timedelta
import random
from typing import Dict, Any


class TaxNoticeTemplate(DocumentTemplate):
    """Generate realistic tax assessment notice documents."""
    
    INCOME_SOURCES = [
        'Salary and Wages',
        'Business Income',
        'Investment Income',
        'Rental Income',
        'Interest',
        'Dividends'
    ]
    
    DEDUCTION_TYPES = [
        'Work Related Expenses',
        'Donations',
        'Investment Expenses',
        'Tax Agent Fees',
        'Income Protection Insurance'
    ]
    
    def generate_data(self) -> Dict[str, Any]:
        """Generate synthetic tax notice data."""
        # Taxpayer details
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        
        # Tax year
        current_year = datetime.now().year
        tax_year_end = random.randint(current_year - 3, current_year - 1)
        tax_year_start = tax_year_end - 1
        
        # Notice date
        notice_date = self.fake.date_between(
            start_date=datetime(tax_year_end, 7, 1),
            end_date=datetime(tax_year_end + 1, 6, 30)
        )
        
        # Income details
        salary = random.uniform(50000, 180000)
        
        # Additional income (sometimes)
        other_income = {}
        if random.random() > 0.6:
            other_income['Interest'] = random.uniform(100, 5000)
        if random.random() > 0.7:
            other_income['Dividends'] = random.uniform(500, 10000)
        if random.random() > 0.8:
            other_income['Rental Income'] = random.uniform(5000, 30000)
        
        total_income = salary + sum(other_income.values())
        
        # Deductions
        deductions = {}
        if random.random() > 0.5:
            deductions['Work Related Expenses'] = random.uniform(500, 5000)
        if random.random() > 0.7:
            deductions['Donations'] = random.uniform(100, 2000)
        if random.random() > 0.8:
            deductions['Tax Agent Fees'] = random.uniform(150, 500)
        
        total_deductions = sum(deductions.values())
        taxable_income = total_income - total_deductions
        
        # Tax calculation (simplified Australian tax brackets)
        tax_payable = self.calculate_tax(taxable_income)
        
        # Medicare levy (2%)
        medicare_levy = taxable_income * 0.02
        
        # Total tax
        total_tax = tax_payable + medicare_levy
        
        # Tax withheld
        tax_withheld = total_tax + random.uniform(-2000, 2000)
        
        # Refund or debt
        difference = tax_withheld - total_tax
        
        return {
            'taxpayer_name': f"{first_name} {last_name}",
            'tfn': self.fake.numerify(text='### ### ###'),
            'address': self.fake.address().replace('\n', ', '),
            'tax_year_start': tax_year_start,
            'tax_year_end': tax_year_end,
            'notice_date': notice_date,
            'notice_number': self.fake.numerify(text='##########'),
            'salary': salary,
            'other_income': other_income,
            'total_income': total_income,
            'deductions': deductions,
            'total_deductions': total_deductions,
            'taxable_income': taxable_income,
            'tax_payable': tax_payable,
            'medicare_levy': medicare_levy,
            'total_tax': total_tax,
            'tax_withheld': tax_withheld,
            'refund_amount': difference if difference > 0 else 0,
            'debt_amount': abs(difference) if difference < 0 else 0,
            'due_date': notice_date + timedelta(days=21) if difference < 0 else None
        }
    
    def calculate_tax(self, taxable_income: float) -> float:
        """Calculate Australian income tax (simplified 2023-24 rates)."""
        if taxable_income <= 18200:
            return 0
        elif taxable_income <= 45000:
            return (taxable_income - 18200) * 0.19
        elif taxable_income <= 120000:
            return 5092 + (taxable_income - 45000) * 0.325
        elif taxable_income <= 180000:
            return 29467 + (taxable_income - 120000) * 0.37
        else:
            return 51667 + (taxable_income - 180000) * 0.45
    
    def draw_content(self, c: canvas.Canvas, data: Dict[str, Any]):
        """Draw tax notice content on canvas."""
        
        # Header - ATO Logo/Name
        c.setFont(self.get_font('bold'), 20)
        c.drawString(30*mm, 275*mm, "Australian Taxation Office")
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, 270*mm, "GPO Box 9990, Sydney NSW 2001")
        c.drawString(30*mm, 267*mm, "Phone: 13 28 61 | www.ato.gov.au")
        
        # Document title
        c.setFont(self.get_font('bold'), 16)
        c.drawString(30*mm, 257*mm, "NOTICE OF ASSESSMENT")
        
        c.setFont(self.get_font('bold'), 12)
        c.drawString(30*mm, 252*mm, 
                    f"Income Tax Year {data['tax_year_start']}-{str(data['tax_year_end'])[2:]}")
        
        # Taxpayer details box
        c.setStrokeColor(colors.grey)
        c.setLineWidth(0.5)
        c.rect(30*mm, 232*mm, 150*mm, 18*mm)
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(35*mm, 245*mm, f"Name: {data['taxpayer_name']}")
        c.drawString(35*mm, 241*mm, f"Tax File Number: {data['tfn']}")
        c.drawString(35*mm, 237*mm, f"Address: {data['address']}")
        c.drawString(35*mm, 233*mm, f"Notice Number: {data['notice_number']}")
        
        c.drawString(120*mm, 245*mm, f"Notice Date: {format_date(data['notice_date'])}")
        
        # Refund/Debt highlight box
        y_pos = 220*mm
        if data['refund_amount'] > 0:
            c.setFillColor(colors.HexColor('#E6F7E6'))
            message = "REFUND DUE TO YOU"
            amount = data['refund_amount']
        else:
            c.setFillColor(colors.HexColor('#FFE6E6'))
            message = "AMOUNT YOU OWE"
            amount = data['debt_amount']
        
        c.rect(30*mm, y_pos - 15*mm, 150*mm, 18*mm, fill=True, stroke=True)
        
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 14)
        c.drawString(35*mm, y_pos - 5*mm, message)
        c.setFont(self.get_font('bold'), 18)
        c.drawString(120*mm, y_pos - 6*mm, format_currency(amount))
        
        if data['debt_amount'] > 0:
            c.setFont(self.get_font('regular'), 9)
            c.drawString(35*mm, y_pos - 11*mm, f"Payment due by: {format_date(data['due_date'])}")
        
        # Income Section
        y_pos = 195*mm
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "INCOME")
        
        y_pos -= 7*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Salary and Wages")
        c.drawString(150*mm, y_pos, format_currency(data['salary']))
        
        for income_type, amount in data['other_income'].items():
            y_pos -= 5*mm
            c.drawString(30*mm, y_pos, income_type)
            c.drawString(150*mm, y_pos, format_currency(amount))
        
        y_pos -= 6*mm
        c.setFont(self.get_font('bold'), 9)
        c.drawString(30*mm, y_pos, "Total Income")
        c.drawString(150*mm, y_pos, format_currency(data['total_income']))
        
        # Deductions Section
        y_pos -= 12*mm
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "DEDUCTIONS")
        
        y_pos -= 7*mm
        c.setFont(self.get_font('regular'), 9)
        
        if data['deductions']:
            for deduction_type, amount in data['deductions'].items():
                c.drawString(30*mm, y_pos, deduction_type)
                c.drawString(150*mm, y_pos, format_currency(amount))
                y_pos -= 5*mm
        else:
            c.drawString(30*mm, y_pos, "No deductions claimed")
            y_pos -= 5*mm
        
        y_pos -= 1*mm
        c.setFont(self.get_font('bold'), 9)
        c.drawString(30*mm, y_pos, "Total Deductions")
        c.drawString(150*mm, y_pos, format_currency(data['total_deductions']))
        
        # Taxable Income
        y_pos -= 8*mm
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "TAXABLE INCOME")
        c.drawString(150*mm, y_pos, format_currency(data['taxable_income']))
        
        # Tax Calculation
        y_pos -= 12*mm
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "TAX CALCULATION")
        
        y_pos -= 7*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Tax on taxable income")
        c.drawString(150*mm, y_pos, format_currency(data['tax_payable']))
        
        y_pos -= 5*mm
        c.drawString(30*mm, y_pos, "Medicare Levy (2%)")
        c.drawString(150*mm, y_pos, format_currency(data['medicare_levy']))
        
        y_pos -= 6*mm
        c.setFont(self.get_font('bold'), 9)
        c.drawString(30*mm, y_pos, "Total Tax Payable")
        c.drawString(150*mm, y_pos, format_currency(data['total_tax']))
        
        # Tax Credits
        y_pos -= 8*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Tax Withheld")
        c.drawString(150*mm, y_pos, format_currency(data['tax_withheld']))
        
        # Summary
        y_pos -= 10*mm
        c.setFillColor(colors.lightgrey)
        c.rect(30*mm, y_pos - 12*mm, 150*mm, 15*mm, fill=True, stroke=True)
        
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 10)
        
        if data['refund_amount'] > 0:
            c.drawString(35*mm, y_pos - 4*mm, "REFUND:")
            c.drawString(150*mm, y_pos - 4*mm, format_currency(data['refund_amount']))
            c.setFont(self.get_font('regular'), 8)
            c.drawString(35*mm, y_pos - 9*mm, "Your refund will be processed within 14 business days")
        else:
            c.drawString(35*mm, y_pos - 4*mm, "AMOUNT OWING:")
            c.drawString(150*mm, y_pos - 4*mm, format_currency(data['debt_amount']))
            c.setFont(self.get_font('regular'), 8)
            c.drawString(35*mm, y_pos - 9*mm, f"Payment due by: {format_date(data['due_date'])}")
        
        # Important information
        y_pos -= 20*mm
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 10)
        c.drawString(30*mm, y_pos, "Important Information")
        
        y_pos -= 5*mm
        c.setFont(self.get_font('regular'), 8)
        c.drawString(30*mm, y_pos, "• This notice is based on the information in your tax return")
        y_pos -= 4*mm
        c.drawString(30*mm, y_pos, "• If you disagree with this assessment, you have 2 years to object")
        y_pos -= 4*mm
        c.drawString(30*mm, y_pos, "• Keep this notice for your records")
        y_pos -= 4*mm
        c.drawString(30*mm, y_pos, "• For payment options, visit www.ato.gov.au or call 13 28 61")
        
        # Footer
        c.setFont(self.get_font('regular'), 7)
        c.drawString(30*mm, 20*mm, "This is an official notice from the Australian Taxation Office")
        c.drawString(30*mm, 17*mm, f"Notice Number: {data['notice_number']} | Issued: {format_date(data['notice_date'])}")
        c.drawString(30*mm, 14*mm, "Page 1 of 1")
