import pandas as pd
import re
from .validator import EmailValidator, PhoneValidator

class DataProcessor:
    def __init__(self):
        self.email_validator = EmailValidator()
        self.phone_validator = PhoneValidator()
    
    def process_data(self, businesses):
        """Process and clean scraped data"""
        df = pd.DataFrame(businesses)
        
        # Remove duplicates
        df = self._remove_duplicates(df)
        
        # Clean and validate emails/websites
        df = self._clean_contacts(df)
        
        # Format data
        df = self._format_data(df)
        
        return df
    
    def _remove_duplicates(self, df):
        """Remove duplicate entries based on name and address"""
        return df.drop_duplicates(subset=['name', 'address'], keep='first')
    
    def _clean_contacts(self, df):
        """Clean and validate contact information"""
        # Extract emails from websites if possible
        df['email'] = df['website'].apply(self._extract_email_from_website)
        
        # Validate emails
        if 'email' in df.columns:
            df['email_valid'] = df['email'].apply(self.email_validator.validate_email)
        
        # Validate phones
        if 'phone' in df.columns:
            df['phone'] = df['phone'].apply(self.phone_validator.format_phone)
            df['phone_valid'] = df['phone'].apply(self.phone_validator.validate_phone)
        
        return df
    
    def _extract_email_from_website(self, website):
        """Try to extract email from website (would need website scraping)"""
        # This is a placeholder - actual implementation would require
        # visiting the website and scraping contact information
        return ""
    
    def _format_data(self, df):
        """Format data consistently"""
        # Clean names
        if 'name' in df.columns:
            df['name'] = df['name'].str.strip().str.title()
        
        # Clean addresses
        if 'address' in df.columns:
            df['address'] = df['address'].str.strip()
        
        return df