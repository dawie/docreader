"""
Payslip document template.
"""
from templates.base import DocumentTemplate, format_currency, format_date
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from datetime import datetime, timedelta
import random
from typing import Dict, Any


class PayslipTemplate(DocumentTemplate):
    """Generate realistic payslip documents."""
    
    COMPANY_NAMES = [
        "Westpac Banking Corporation",
        "Commonwealth Bank",
        "ANZ Financial Services",
        "National Australia Bank",
        "Macquarie Group Limited",
        "Suncorp Group",
        "Bendigo and Adelaide Bank",
        "AMP Limited"
    ]
    
    def generate_data(self) -> Dict[str, Any]:
        """Generate synthetic payslip data."""
        # Employee details
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        
        # Salary details
        annual_salary = random.randint(50000, 150000)
        pay_period = random.choice(['Weekly', 'Fortnightly', 'Monthly'])
        
        if pay_period == 'Weekly':
            gross_pay = annual_salary / 52
            periods_per_year = 52
        elif pay_period == 'Fortnightly':
            gross_pay = annual_salary / 26
            periods_per_year = 26
        else:  # Monthly
            gross_pay = annual_salary / 12
            periods_per_year = 12
        
        # Tax calculation (simplified Australian tax)
        tax_rate = 0.19 if annual_salary < 45000 else 0.325 if annual_salary < 120000 else 0.37
        tax = gross_pay * tax_rate
        
        # Superannuation (11% in Australia)
        super_contribution = gross_pay * 0.11
        
        # Other deductions
        deductions = {}
        if random.random() > 0.7:
            deductions['Health Insurance'] = random.uniform(50, 150)
        if random.random() > 0.8:
            deductions['Union Fees'] = random.uniform(10, 30)
        
        total_deductions = tax + sum(deductions.values())
        net_pay = gross_pay - total_deductions
        
        # Pay period dates
        pay_date = self.fake.date_between(start_date='-3m', end_date='today')
        if pay_period == 'Weekly':
            period_start = pay_date - timedelta(days=7)
        elif pay_period == 'Fortnightly':
            period_start = pay_date - timedelta(days=14)
        else:
            period_start = pay_date - timedelta(days=30)
        
        return {
            'company_name': random.choice(self.COMPANY_NAMES),
            'company_abn': self.fake.numerify(text='## ### ### ###'),
            'company_address': self.fake.address().replace('\n', ', '),
            'employee_name': f"{first_name} {last_name}",
            'employee_id': self.fake.numerify(text='EMP#####'),
            'employee_address': self.fake.address().replace('\n', ', '),
            'pay_period': pay_period,
            'period_start': period_start,
            'period_end': pay_date,
            'pay_date': pay_date,
            'annual_salary': annual_salary,
            'gross_pay': gross_pay,
            'tax': tax,
            'super': super_contribution,
            'deductions': deductions,
            'total_deductions': total_deductions,
            'net_pay': net_pay,
            'ytd_gross': gross_pay * random.randint(1, periods_per_year),
            'ytd_tax': tax * random.randint(1, periods_per_year),
            'bank_account': f"{self.fake.numerify(text='###-###')} {self.fake.numerify(text='########')}"
        }
    
    def draw_content(self, c: canvas.Canvas, data: Dict[str, Any]):
        """Draw payslip content on canvas."""
        # Header - Company Info
        c.setFont(self.get_font('bold'), 16)
        c.drawString(30*mm, 270*mm, data['company_name'])
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, 265*mm, f"ABN: {data['company_abn']}")
        c.drawString(30*mm, 262*mm, data['company_address'])
        
        # Title
        c.setFont(self.get_font('bold'), 14)
        c.drawString(30*mm, 250*mm, "PAYSLIP")
        
        # Employee Details Box
        c.setStrokeColor(colors.grey)
        c.setLineWidth(0.5)
        c.rect(30*mm, 230*mm, 150*mm, 15*mm)
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(35*mm, 240*mm, f"Employee: {data['employee_name']}")
        c.drawString(35*mm, 236*mm, f"Employee ID: {data['employee_id']}")
        c.drawString(120*mm, 240*mm, f"Pay Period: {data['pay_period']}")
        c.drawString(120*mm, 236*mm, f"Pay Date: {format_date(data['pay_date'])}")
        c.drawString(35*mm, 232*mm, f"Period: {format_date(data['period_start'])} - {format_date(data['period_end'])}")
        
        # Earnings Section
        y_pos = 220*mm
        c.setFont(self.get_font('bold'), 10)
        c.drawString(30*mm, y_pos, "EARNINGS")
        
        y_pos -= 5*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Description")
        c.drawString(100*mm, y_pos, "Rate")
        c.drawString(140*mm, y_pos, "Amount")
        
        y_pos -= 1*mm
        c.line(30*mm, y_pos, 180*mm, y_pos)
        
        y_pos -= 5*mm
        c.drawString(30*mm, y_pos, f"{data['pay_period']} Salary")
        c.drawString(100*mm, y_pos, format_currency(data['annual_salary']) + " p.a.")
        c.drawString(140*mm, y_pos, format_currency(data['gross_pay']))
        
        # Deductions Section
        y_pos -= 10*mm
        c.setFont(self.get_font('bold'), 10)
        c.drawString(30*mm, y_pos, "DEDUCTIONS")
        
        y_pos -= 5*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Description")
        c.drawString(140*mm, y_pos, "Amount")
        
        y_pos -= 1*mm
        c.line(30*mm, y_pos, 180*mm, y_pos)
        
        y_pos -= 5*mm
        c.drawString(30*mm, y_pos, "PAYG Tax")
        c.drawString(140*mm, y_pos, format_currency(data['tax']))
        
        for deduction_name, amount in data['deductions'].items():
            y_pos -= 5*mm
            c.drawString(30*mm, y_pos, deduction_name)
            c.drawString(140*mm, y_pos, format_currency(amount))
        
        # Superannuation
        y_pos -= 10*mm
        c.setFont(self.get_font('bold'), 10)
        c.drawString(30*mm, y_pos, "SUPERANNUATION")
        
        y_pos -= 5*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Employer Contribution (11%)")
        c.drawString(140*mm, y_pos, format_currency(data['super']))
        
        # Summary Box
        y_pos -= 15*mm
        c.setFillColor(colors.lightgrey)
        c.rect(30*mm, y_pos - 15*mm, 150*mm, 20*mm, fill=True, stroke=True)
        
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 10)
        c.drawString(35*mm, y_pos - 5*mm, "Gross Pay:")
        c.drawString(140*mm, y_pos - 5*mm, format_currency(data['gross_pay']))
        
        c.drawString(35*mm, y_pos - 10*mm, "Total Deductions:")
        c.drawString(140*mm, y_pos - 10*mm, format_currency(data['total_deductions']))
        
        c.setFont(self.get_font('bold'), 12)
        c.drawString(35*mm, y_pos - 16*mm, "NET PAY:")
        c.drawString(140*mm, y_pos - 16*mm, format_currency(data['net_pay']))
        
        # YTD Summary
        y_pos -= 25*mm
        c.setFillColor(colors.black)
        c.setFont(self.get_font('regular'), 8)
        c.drawString(30*mm, y_pos, f"Year to Date - Gross: {format_currency(data['ytd_gross'])}  |  Tax: {format_currency(data['ytd_tax'])}")
        
        # Payment details
        y_pos -= 10*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, f"Payment Method: Direct Deposit to Account {data['bank_account']}")
        
        # Footer
        c.setFont(self.get_font('regular'), 7)
        c.drawString(30*mm, 20*mm, "This is a computer-generated document. No signature required.")
        c.drawString(30*mm, 17*mm, f"Generated: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
