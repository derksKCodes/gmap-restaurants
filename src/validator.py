import re
import phonenumbers
from validate_email_address import validate_email
import pandas as pd
class EmailValidator:
    def validate_email(self, email):
        """Validate email format and existence"""
        if not email or pd.isna(email):
            return False
        
        # Check format
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return False
        
        # Check domain (simple validation without actually sending email)
        try:
            return validate_email(email, verify=True)
        except:
            return True  # Fallback to true if verification fails

class PhoneValidator:
    def format_phone(self, phone):
        """Format phone number consistently"""
        if not phone or pd.isna(phone):
            return ""
        
        try:
            parsed = phonenumbers.parse(phone, "US")
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except:
            return phone  # Return original if parsing fails
    
    def validate_phone(self, phone):
        """Validate phone number"""
        if not phone or pd.isna(phone):
            return False
        
        try:
            parsed = phonenumbers.parse(phone, "US")
            return phonenumbers.is_valid_number(parsed)
        except:
            return False