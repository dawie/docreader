"""
Utility Bill document template.
"""
from templates.base import DocumentTemplate, format_currency, format_date
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from datetime import datetime, timedelta
import random
from typing import Dict, Any


class UtilityBillTemplate(DocumentTemplate):
    """Generate realistic utility bill documents."""
    
    UTILITY_PROVIDERS = {
        'electricity': [
            {'name': 'AGL Energy', 'abn': '74 115 061 375'},
            {'name': 'Origin Energy', 'abn': '30 000 051 696'},
            {'name': 'EnergyAustralia', 'abn': '99 086 014 968'},
            {'name': 'Red Energy', 'abn': '60 107 479 372'},
            {'name': 'Alinta Energy', 'abn': '39 149 229 998'}
        ],
        'gas': [
            {'name': 'AGL Gas', 'abn': '74 115 061 375'},
            {'name': 'Origin Gas', 'abn': '30 000 051 696'},
            {'name': 'Simply Energy', 'abn': '67 269 241 237'}
        ],
        'water': [
            {'name': 'Sydney Water', 'abn': '49 776 225 038'},
            {'name': 'Yarra Valley Water', 'abn': '58 006 902 650'},
            {'name': 'Urban Utilities', 'abn': '86 673 835 011'},
            {'name': 'SA Water', 'abn': '69 336 525 019'}
        ]
    }
    
    def generate_usage_data(self, utility_type: str) -> Dict[str, Any]:
        """Generate usage data based on utility type."""
        if utility_type == 'electricity':
            # kWh usage
            daily_usage = random.uniform(10, 40)
            days = random.randint(28, 92)  # 1-3 months
            total_usage = daily_usage * days
            rate = random.uniform(0.25, 0.35)  # per kWh
            usage_charge = total_usage * rate
            supply_charge = days * random.uniform(0.80, 1.20)
            
            return {
                'unit': 'kWh',
                'total_usage': round(total_usage, 2),
                'daily_average': round(daily_usage, 2),
                'rate': rate,
                'usage_charge': usage_charge,
                'supply_charge': supply_charge,
                'days': days
            }
        
        elif utility_type == 'gas':
            # MJ usage
            daily_usage = random.uniform(5, 30)
            days = random.randint(28, 92)
            total_usage = daily_usage * days
            rate = random.uniform(0.02, 0.04)  # per MJ
            usage_charge = total_usage * rate
            supply_charge = days * random.uniform(0.60, 0.90)
            
            return {
                'unit': 'MJ',
                'total_usage': round(total_usage, 2),
                'daily_average': round(daily_usage, 2),
                'rate': rate,
                'usage_charge': usage_charge,
                'supply_charge': supply_charge,
                'days': days
            }
        
        else:  # water
            # kL usage
            daily_usage = random.uniform(0.3, 1.5)
            days = random.randint(28, 92)
            total_usage = daily_usage * days
            rate = random.uniform(2.00, 3.50)  # per kL
            usage_charge = total_usage * rate
            supply_charge = days * random.uniform(0.50, 0.80)
            
            return {
                'unit': 'kL',
                'total_usage': round(total_usage, 2),
                'daily_average': round(daily_usage, 2),
                'rate': rate,
                'usage_charge': usage_charge,
                'supply_charge': supply_charge,
                'days': days
            }
    
    def generate_data(self) -> Dict[str, Any]:
        """Generate synthetic utility bill data."""
        # Select utility type
        utility_type = random.choice(['electricity', 'gas', 'water'])
        provider = random.choice(self.UTILITY_PROVIDERS[utility_type])
        
        # Account details
        account_number = self.fake.numerify(text='##########')
        
        # Customer details
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        
        # Billing period
        issue_date = self.fake.date_between(start_date='-2m', end_date='today')
        due_date = issue_date + timedelta(days=14)
        
        # Usage data
        usage = self.generate_usage_data(utility_type)
        period_end = issue_date
        period_start = period_end - timedelta(days=usage['days'])
        
        # Calculate total
        subtotal = usage['usage_charge'] + usage['supply_charge']
        gst = subtotal * 0.1
        total_amount = subtotal + gst
        
        # Previous balance
        previous_balance = random.uniform(-50, 200) if random.random() > 0.7 else 0
        amount_due = total_amount + previous_balance
        
        return {
            'utility_type': utility_type.title(),
            'provider_name': provider['name'],
            'provider_abn': provider['abn'],
            'provider_address': self.fake.address().replace('\n', ', '),
            'provider_phone': self.fake.numerify(text='13 ## ##'),
            'account_number': account_number,
            'customer_name': f"{first_name} {last_name}",
            'service_address': self.fake.address().replace('\n', ', '),
            'issue_date': issue_date,
            'due_date': due_date,
            'period_start': period_start,
            'period_end': period_end,
            'usage': usage,
            'subtotal': subtotal,
            'gst': gst,
            'total_amount': total_amount,
            'previous_balance': previous_balance,
            'amount_due': amount_due,
            'meter_number': self.fake.numerify(text='########'),
            'reference_number': self.fake.numerify(text='################')
        }
    
    def draw_content(self, c: canvas.Canvas, data: Dict[str, Any]):
        """Draw utility bill content on canvas."""
        
        # Header - Provider Info
        c.setFont(self.get_font('bold'), 18)
        c.drawString(30*mm, 275*mm, data['provider_name'])
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, 270*mm, f"ABN: {data['provider_abn']}")
        c.drawString(30*mm, 267*mm, data['provider_address'])
        c.drawString(30*mm, 264*mm, f"Phone: {data['provider_phone']}")
        
        # Bill type
        c.setFont(self.get_font('bold'), 14)
        c.drawString(30*mm, 255*mm, f"{data['utility_type']} Bill")
        
        # Account details box
        c.setStrokeColor(colors.grey)
        c.setLineWidth(0.5)
        c.rect(30*mm, 235*mm, 150*mm, 18*mm)
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(35*mm, 248*mm, f"Account Number: {data['account_number']}")
        c.drawString(35*mm, 244*mm, f"Customer: {data['customer_name']}")
        c.drawString(35*mm, 240*mm, f"Service Address: {data['service_address']}")
        c.drawString(35*mm, 236*mm, f"Meter Number: {data['meter_number']}")
        
        c.drawString(120*mm, 248*mm, f"Issue Date: {format_date(data['issue_date'])}")
        c.drawString(120*mm, 244*mm, f"Due Date: {format_date(data['due_date'])}")
        c.drawString(120*mm, 240*mm, f"Reference: {data['reference_number']}")
        
        # Amount Due Box (highlighted)
        y_pos = 220*mm
        c.setFillColor(colors.HexColor('#FFE6E6'))
        c.rect(30*mm, y_pos - 15*mm, 150*mm, 18*mm, fill=True, stroke=True)
        
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 12)
        c.drawString(35*mm, y_pos - 5*mm, "AMOUNT DUE:")
        c.setFont(self.get_font('bold'), 16)
        c.drawString(120*mm, y_pos - 5*mm, format_currency(data['amount_due']))
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(35*mm, y_pos - 10*mm, f"Please pay by: {format_date(data['due_date'])}")
        
        # Billing Period
        y_pos = 195*mm
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "Billing Period")
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos - 5*mm, 
                    f"{format_date(data['period_start'])} to {format_date(data['period_end'])} ({data['usage']['days']} days)")
        
        # Usage Summary
        y_pos -= 15*mm
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "Usage Summary")
        
        y_pos -= 7*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, f"Total {data['utility_type']} Used:")
        c.drawString(100*mm, y_pos, f"{data['usage']['total_usage']} {data['usage']['unit']}")
        
        y_pos -= 5*mm
        c.drawString(30*mm, y_pos, f"Daily Average:")
        c.drawString(100*mm, y_pos, f"{data['usage']['daily_average']} {data['usage']['unit']}")
        
        # Charges Breakdown
        y_pos -= 15*mm
        c.setFont(self.get_font('bold'), 11)
        c.drawString(30*mm, y_pos, "Charges")
        
        y_pos -= 7*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "Description")
        c.drawString(120*mm, y_pos, "Usage")
        c.drawString(150*mm, y_pos, "Amount")
        
        y_pos -= 2*mm
        c.line(30*mm, y_pos, 180*mm, y_pos)
        
        # Usage charge
        y_pos -= 5*mm
        c.drawString(30*mm, y_pos, f"{data['utility_type']} Usage Charge")
        c.drawString(120*mm, y_pos, f"{data['usage']['total_usage']} {data['usage']['unit']}")
        c.drawString(150*mm, y_pos, format_currency(data['usage']['usage_charge']))
        
        # Supply charge
        y_pos -= 5*mm
        c.drawString(30*mm, y_pos, f"Supply Charge ({data['usage']['days']} days)")
        c.drawString(150*mm, y_pos, format_currency(data['usage']['supply_charge']))
        
        # Subtotal
        y_pos -= 7*mm
        c.setFont(self.get_font('bold'), 9)
        c.drawString(30*mm, y_pos, "Subtotal")
        c.drawString(150*mm, y_pos, format_currency(data['subtotal']))
        
        # GST
        y_pos -= 5*mm
        c.setFont(self.get_font('regular'), 9)
        c.drawString(30*mm, y_pos, "GST (10%)")
        c.drawString(150*mm, y_pos, format_currency(data['gst']))
        
        # Total
        y_pos -= 7*mm
        c.setFont(self.get_font('bold'), 10)
        c.drawString(30*mm, y_pos, "Total Current Charges")
        c.drawString(150*mm, y_pos, format_currency(data['total_amount']))
        
        # Previous balance if any
        if abs(data['previous_balance']) > 0.01:
            y_pos -= 5*mm
            c.setFont(self.get_font('regular'), 9)
            balance_text = "Previous Balance" if data['previous_balance'] > 0 else "Credit Balance"
            c.drawString(30*mm, y_pos, balance_text)
            c.drawString(150*mm, y_pos, format_currency(abs(data['previous_balance'])))
        
        # Amount Due
        y_pos -= 7*mm
        c.setFillColor(colors.HexColor('#CC0000'))
        c.setFont(self.get_font('bold'), 12)
        c.drawString(30*mm, y_pos, "AMOUNT DUE")
        c.drawString(150*mm, y_pos, format_currency(data['amount_due']))
        
        # Payment options
        y_pos -= 15*mm
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 10)
        c.drawString(30*mm, y_pos, "Payment Options")
        
        y_pos -= 5*mm
        c.setFont(self.get_font('regular'), 8)
        c.drawString(30*mm, y_pos, f"• Online: www.{data['provider_name'].lower().replace(' ', '')}.com.au")
        y_pos -= 4*mm
        c.drawString(30*mm, y_pos, f"• Phone: {data['provider_phone']}")
        y_pos -= 4*mm
        c.drawString(30*mm, y_pos, "• BPAY: Use your reference number above")
        y_pos -= 4*mm
        c.drawString(30*mm, y_pos, "• Direct Debit: Set up automatic payments")
        
        # Footer
        c.setFont(self.get_font('regular'), 7)
        c.drawString(30*mm, 20*mm, f"This is a tax invoice. ABN: {data['provider_abn']}")
        c.drawString(30*mm, 17*mm, "Please retain this bill for your records.")
        c.drawString(30*mm, 14*mm, f"Page 1 of 1 | Account: {data['account_number']} | Issued: {format_date(data['issue_date'])}")
