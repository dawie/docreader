"""
Bank Statement document template.
"""
from templates.base import DocumentTemplate, format_currency, format_date
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from datetime import datetime, timedelta
import random
from typing import Dict, Any, List


class BankStatementTemplate(DocumentTemplate):
    """Generate realistic bank statement documents."""
    
    BANKS = [
        {"name": "Commonwealth Bank", "bsb": "062-000"},
        {"name": "Westpac", "bsb": "032-000"},
        {"name": "ANZ", "bsb": "013-000"},
        {"name": "NAB", "bsb": "083-000"},
        {"name": "Bendigo Bank", "bsb": "633-000"},
    ]
    
    TRANSACTION_TYPES = {
        'debit': [
            'EFTPOS Purchase',
            'Direct Debit',
            'ATM Withdrawal',
            'Online Purchase',
            'Bill Payment',
            'Transfer Out'
        ],
        'credit': [
            'Salary Credit',
            'Transfer In',
            'Interest Credit',
            'Refund',
            'Deposit'
        ]
    }
    
    MERCHANTS = [
        'Woolworths', 'Coles', 'IGA', 'Aldi',
        'Shell', 'BP', '7-Eleven', 'Caltex',
        'Amazon', 'eBay', 'JB Hi-Fi', 'Harvey Norman',
        'Telstra', 'Optus', 'Vodafone',
        'AGL Energy', 'Origin Energy',
        'Netflix', 'Spotify', 'Stan',
        'Uber', 'Uber Eats', 'Menulog',
        'Chemist Warehouse', 'Priceline',
        'Bunnings', 'Officeworks'
    ]
    
    def generate_transactions(self, start_date: datetime, end_date: datetime, 
                             opening_balance: float) -> List[Dict[str, Any]]:
        """Generate realistic transaction history."""
        transactions = []
        current_date = start_date
        balance = opening_balance
        
        # Generate 20-50 transactions
        num_transactions = random.randint(20, 50)
        
        for _ in range(num_transactions):
            # Random date within period
            days_diff = (end_date - start_date).days
            current_date = start_date + timedelta(days=random.randint(0, days_diff))
            
            # Determine transaction type (more debits than credits)
            is_credit = random.random() > 0.7
            
            if is_credit:
                trans_type = random.choice(self.TRANSACTION_TYPES['credit'])
                if trans_type == 'Salary Credit':
                    amount = random.uniform(2000, 6000)
                    description = f"{trans_type} - {self.fake.company()}"
                elif trans_type == 'Interest Credit':
                    amount = random.uniform(0.50, 50)
                    description = trans_type
                else:
                    amount = random.uniform(10, 500)
                    description = f"{trans_type} - {self.fake.name()}"
                
                balance += amount
                debit = None
                credit = amount
            else:
                trans_type = random.choice(self.TRANSACTION_TYPES['debit'])
                
                if trans_type in ['EFTPOS Purchase', 'Online Purchase']:
                    merchant = random.choice(self.MERCHANTS)
                    amount = random.uniform(5, 300)
                    description = f"{trans_type} - {merchant}"
                elif trans_type == 'ATM Withdrawal':
                    amount = random.choice([20, 50, 100, 200])
                    description = f"{trans_type} - {self.fake.street_name()} ATM"
                elif trans_type == 'Bill Payment':
                    amount = random.uniform(50, 500)
                    description = f"{trans_type} - {random.choice(['AGL', 'Origin', 'Telstra', 'Optus'])}"
                else:
                    amount = random.uniform(10, 1000)
                    description = trans_type
                
                balance -= amount
                debit = amount
                credit = None
            
            transactions.append({
                'date': current_date,
                'description': description,
                'debit': debit,
                'credit': credit,
                'balance': balance
            })
        
        # Sort by date
        transactions.sort(key=lambda x: x['date'])
        
        # Recalculate balances in order
        balance = opening_balance
        for trans in transactions:
            if trans['credit']:
                balance += trans['credit']
            else:
                balance -= trans['debit']
            trans['balance'] = balance
        
        return transactions
    
    def generate_data(self) -> Dict[str, Any]:
        """Generate synthetic bank statement data."""
        bank = random.choice(self.BANKS)
        
        # Account details
        account_number = self.fake.numerify(text='##########')
        
        # Statement period (last month)
        end_date = self.fake.date_between(start_date='-1m', end_date='today')
        start_date = end_date - timedelta(days=30)
        
        # Account holder
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        
        # Balances
        opening_balance = random.uniform(1000, 10000)
        
        # Generate transactions
        transactions = self.generate_transactions(start_date, end_date, opening_balance)
        
        closing_balance = transactions[-1]['balance'] if transactions else opening_balance
        
        return {
            'bank_name': bank['name'],
            'bsb': bank['bsb'],
            'account_number': account_number,
            'account_name': f"{first_name} {last_name}",
            'account_type': random.choice(['Everyday Account', 'Savings Account', 'Complete Access']),
            'address': self.fake.address().replace('\n', ', '),
            'statement_period_start': start_date,
            'statement_period_end': end_date,
            'opening_balance': opening_balance,
            'closing_balance': closing_balance,
            'transactions': transactions
        }
    
    def draw_content(self, c: canvas.Canvas, data: Dict[str, Any]):
        """Draw bank statement content on canvas."""
        
        # Header - Bank Logo/Name
        c.setFont(self.get_font('bold'), 18)
        c.drawString(30*mm, 275*mm, data['bank_name'])
        
        # Statement Title
        c.setFont(self.get_font('bold'), 14)
        c.drawString(30*mm, 265*mm, "BANK STATEMENT")
        
        # Account Details Box
        c.setStrokeColor(colors.grey)
        c.setLineWidth(0.5)
        c.rect(30*mm, 245*mm, 150*mm, 18*mm)
        
        c.setFont(self.get_font('regular'), 9)
        c.drawString(35*mm, 258*mm, f"Account Name: {data['account_name']}")
        c.drawString(35*mm, 254*mm, f"Account Type: {data['account_type']}")
        c.drawString(35*mm, 250*mm, f"BSB: {data['bsb']}")
        c.drawString(35*mm, 246*mm, f"Account Number: {data['account_number']}")
        
        c.drawString(120*mm, 258*mm, f"Statement Period:")
        c.drawString(120*mm, 254*mm, f"{format_date(data['statement_period_start'])}")
        c.drawString(120*mm, 250*mm, f"to {format_date(data['statement_period_end'])}")
        
        # Address
        c.setFont(self.get_font('regular'), 8)
        c.drawString(30*mm, 240*mm, data['address'])
        
        # Balance Summary
        y_pos = 230*mm
        c.setFillColor(colors.lightgrey)
        c.rect(30*mm, y_pos - 10*mm, 150*mm, 12*mm, fill=True, stroke=True)
        
        c.setFillColor(colors.black)
        c.setFont(self.get_font('bold'), 10)
        c.drawString(35*mm, y_pos - 4*mm, "Opening Balance:")
        c.drawString(90*mm, y_pos - 4*mm, format_currency(data['opening_balance']))
        c.drawString(35*mm, y_pos - 8*mm, "Closing Balance:")
        c.drawString(90*mm, y_pos - 8*mm, format_currency(data['closing_balance']))
        
        # Transactions Header
        y_pos = 210*mm
        c.setFont(self.get_font('bold'), 9)
        c.drawString(30*mm, y_pos, "Date")
        c.drawString(55*mm, y_pos, "Description")
        c.drawString(130*mm, y_pos, "Debit")
        c.drawString(150*mm, y_pos, "Credit")
        c.drawString(170*mm, y_pos, "Balance")
        
        y_pos -= 2*mm
        c.line(30*mm, y_pos, 180*mm, y_pos)
        
        # Transactions (show up to 25)
        c.setFont(self.get_font('regular'), 8)
        y_pos -= 5*mm
        
        for i, trans in enumerate(data['transactions'][:25]):
            if y_pos < 30*mm:  # Stop if we run out of space
                break
            
            c.drawString(30*mm, y_pos, format_date(trans['date']))
            
            # Truncate description if too long
            desc = trans['description']
            if len(desc) > 35:
                desc = desc[:32] + "..."
            c.drawString(55*mm, y_pos, desc)
            
            if trans['debit']:
                c.drawString(130*mm, y_pos, format_currency(trans['debit']))
            
            if trans['credit']:
                c.drawString(150*mm, y_pos, format_currency(trans['credit']))
            
            c.drawString(170*mm, y_pos, format_currency(trans['balance']))
            
            y_pos -= 5*mm
        
        # Footer
        c.setFont(self.get_font('regular'), 7)
        c.drawString(30*mm, 20*mm, f"Statement generated on {datetime.now().strftime('%d/%m/%Y')}")
        c.drawString(30*mm, 17*mm, "Please check your statement carefully and report any discrepancies within 30 days.")
        c.drawString(30*mm, 14*mm, f"Page 1 of 1 | {data['bank_name']} | BSB: {data['bsb']} | Account: {data['account_number']}")
