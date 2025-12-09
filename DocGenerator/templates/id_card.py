"""
ID Card / Driver's License document template.
"""
from templates.base import DocumentTemplate, format_date
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import landscape, A4
from datetime import datetime, timedelta
import random
from typing import Dict, Any


class IDCardTemplate(DocumentTemplate):
    """Generate realistic ID card / driver's license documents."""
    
    STATES = {
        'NSW': 'New South Wales',
        'VIC': 'Victoria',
        'QLD': 'Queensland',
        'WA': 'Western Australia',
        'SA': 'South Australia',
        'TAS': 'Tasmania',
        'ACT': 'Australian Capital Territory',
        'NT': 'Northern Territory'
    }
    
    LICENSE_CLASSES = ['C', 'C-A', 'LR', 'MR', 'HR', 'HC', 'MC', 'R']
    
    EYE_COLORS = ['BRN', 'BLU', 'GRN', 'HZL', 'GRY']
    
    def __init__(self, faker_instance):
        """Initialize with landscape orientation for ID card."""
        super().__init__(faker_instance)
        self.page_size = landscape(A4)
        self.width, self.height = self.page_size
    
    def generate_data(self) -> Dict[str, Any]:
        """Generate synthetic ID card data."""
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        
        # Birth date (18-80 years old)
        birth_date = self.fake.date_of_birth(minimum_age=18, maximum_age=80)
        
        # License details
        issue_date = self.fake.date_between(start_date='-5y', end_date='-1y')
        expiry_date = issue_date + timedelta(days=365*5)  # 5 year validity
        
        state_code = random.choice(list(self.STATES.keys()))
        
        return {
            'card_type': random.choice(['Driver License', "Driver's Licence"]),
            'state': state_code,
            'state_full': self.STATES[state_code],
            'license_number': self.fake.numerify(text='########'),
            'card_number': self.fake.numerify(text='#### #### #### ####'),
            'first_name': first_name,
            'last_name': last_name,
            'full_name': f"{first_name} {last_name}",
            'date_of_birth': birth_date,
            'address': self.fake.street_address(),
            'suburb': self.fake.city(),
            'postcode': self.fake.postcode(),
            'issue_date': issue_date,
            'expiry_date': expiry_date,
            'license_class': random.choice(self.LICENSE_CLASSES),
            'sex': random.choice(['M', 'F']),
            'height': random.randint(150, 195),  # cm
            'eye_color': random.choice(self.EYE_COLORS),
            'conditions': random.choice(['NONE', 'B - Corrective Lenses', 'NONE', 'NONE'])  # Most have no conditions
        }
    
    def draw_content(self, c: canvas.Canvas, data: Dict[str, Any]):
        """Draw ID card content on canvas."""
        
        # Card background
        c.setFillColor(colors.HexColor('#F0F0F0'))
        c.rect(20*mm, 20*mm, 250*mm, 130*mm, fill=True, stroke=False)
        
        # Header bar with state color
        state_colors = {
            'NSW': colors.HexColor('#0066CC'),
            'VIC': colors.HexColor('#003DA5'),
            'QLD': colors.HexColor('#8B0000'),
            'WA': colors.HexColor('#FFD700'),
            'SA': colors.HexColor('#CC0000'),
            'TAS': colors.HexColor('#006633'),
            'ACT': colors.HexColor('#0033CC'),
            'NT': colors.HexColor('#CC6600')
        }
        
        c.setFillColor(state_colors.get(data['state'], colors.blue))
        c.rect(20*mm, 130*mm, 250*mm, 20*mm, fill=True, stroke=False)
        
        # State name in header
        c.setFillColor(colors.white)
        c.setFont(self.get_font('bold'), 16)
        c.drawString(25*mm, 140*mm, data['state_full'])
        
        # Card type
        c.setFont(self.get_font('bold'), 12)
        c.drawString(25*mm, 135*mm, data['card_type'].upper())
        
        # Photo placeholder (left side)
        c.setFillColor(colors.lightgrey)
        c.rect(25*mm, 70*mm, 40*mm, 50*mm, fill=True, stroke=True)
        c.setFillColor(colors.grey)
        c.setFont(self.get_font('regular'), 10)
        c.drawCentredString(45*mm, 92*mm, "PHOTO")
        
        # Main details (right of photo)
        c.setFillColor(colors.black)
        x_offset = 70*mm
        y_pos = 115*mm
        
        # License Number
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset, y_pos, "License No.")
        c.setFont(self.get_font('regular'), 11)
        c.drawString(x_offset + 25*mm, y_pos, data['license_number'])
        
        # Card Number
        y_pos -= 6*mm
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset, y_pos, "Card No.")
        c.setFont(self.get_font('regular'), 9)
        c.drawString(x_offset + 25*mm, y_pos, data['card_number'])
        
        # Name
        y_pos -= 8*mm
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset, y_pos, "Name")
        c.setFont(self.get_font('bold'), 12)
        c.drawString(x_offset + 25*mm, y_pos, data['full_name'].upper())
        
        # Date of Birth
        y_pos -= 8*mm
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset, y_pos, "Date of Birth")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(x_offset + 25*mm, y_pos, format_date(data['date_of_birth']))
        
        # Address
        y_pos -= 6*mm
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset, y_pos, "Address")
        c.setFont(self.get_font('regular'), 9)
        c.drawString(x_offset + 25*mm, y_pos, data['address'])
        y_pos -= 4*mm
        c.drawString(x_offset + 25*mm, y_pos, f"{data['suburb']} {data['state']} {data['postcode']}")
        
        # Physical details section
        y_pos -= 8*mm
        details_x = x_offset
        
        c.setFont(self.get_font('bold'), 8)
        c.drawString(details_x, y_pos, "Sex")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(details_x + 15*mm, y_pos, data['sex'])
        
        c.setFont(self.get_font('bold'), 8)
        c.drawString(details_x + 30*mm, y_pos, "Height")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(details_x + 45*mm, y_pos, f"{data['height']} cm")
        
        c.setFont(self.get_font('bold'), 8)
        c.drawString(details_x + 65*mm, y_pos, "Eyes")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(details_x + 80*mm, y_pos, data['eye_color'])
        
        # License Class
        y_pos -= 6*mm
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset, y_pos, "Class")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(x_offset + 15*mm, y_pos, data['license_class'])
        
        # Conditions
        c.setFont(self.get_font('bold'), 8)
        c.drawString(x_offset + 30*mm, y_pos, "Conditions")
        c.setFont(self.get_font('regular'), 9)
        c.drawString(x_offset + 50*mm, y_pos, data['conditions'])
        
        # Dates section (bottom)
        y_pos = 50*mm
        
        # Issue Date
        c.setFont(self.get_font('bold'), 8)
        c.drawString(25*mm, y_pos, "Issue Date")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(25*mm, y_pos - 4*mm, format_date(data['issue_date']))
        
        # Expiry Date
        c.setFont(self.get_font('bold'), 8)
        c.drawString(60*mm, y_pos, "Expiry Date")
        c.setFont(self.get_font('regular'), 10)
        c.drawString(60*mm, y_pos - 4*mm, format_date(data['expiry_date']))
        
        # Signature placeholder
        c.setStrokeColor(colors.grey)
        c.line(100*mm, 48*mm, 160*mm, 48*mm)
        c.setFont(self.get_font('regular'), 7)
        c.drawString(100*mm, 44*mm, "Signature of License Holder")
        
        # Security features text
        c.setFont(self.get_font('regular'), 6)
        c.setFillColor(colors.grey)
        c.drawString(25*mm, 25*mm, "This license contains security features. Hold to light to verify authenticity.")
        
        # State logo placeholder (right side)
        c.setStrokeColor(colors.grey)
        c.setFillColor(colors.white)
        c.circle(240*mm, 95*mm, 20*mm, fill=True, stroke=True)
        c.setFillColor(colors.grey)
        c.setFont(self.get_font('regular'), 8)
        c.drawCentredString(240*mm, 93*mm, data['state'])
        c.drawCentredString(240*mm, 88*mm, "GOVT")
