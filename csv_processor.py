import pandas as pd
import re
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class CSVProcessor:
    """Process CSV files containing phone numbers for bulk calling."""
    
    def __init__(self, csv_path: str, phone_column: str = 'phone_number'):
        """
        Initialize CSV processor.
        
        Args:
            csv_path: Path to CSV file
            phone_column: Name of column containing phone numbers
        """
        self.csv_path = csv_path
        self.phone_column = phone_column
        self.df = None
        self.valid_numbers = []
        self.invalid_numbers = []
        
    def load_csv(self) -> bool:
        """Load CSV file and validate structure."""
        try:
            self.df = pd.read_csv(self.csv_path)
            logger.info(f"Successfully loaded CSV with {len(self.df)} rows")
            
            if self.phone_column not in self.df.columns:
                available_columns = ', '.join(self.df.columns)
                logger.error(f"Column '{self.phone_column}' not found. Available columns: {available_columns}")
                return False
                
            return True
        except FileNotFoundError:
            logger.error(f"CSV file not found: {self.csv_path}")
            return False
        except Exception as e:
            logger.error(f"Error loading CSV: {str(e)}")
            return False
    
    def validate_phone_number(self, phone: str) -> Optional[str]:
        """
        Validate and format phone number.
        
        Args:
            phone: Raw phone number string
            
        Returns:
            Formatted phone number or None if invalid
        """
        if pd.isna(phone):
            return None
            
        # Remove all non-numeric characters except +
        phone = str(phone).strip()
        phone = re.sub(r'[^\d+]', '', phone)
        
        # Validate format
        if not phone:
            return None
            
        # If starts with +, keep it
        if phone.startswith('+'):
            if len(phone) < 8 or len(phone) > 15:
                return None
            return phone
        else:
            # Add + prefix if not present
            if len(phone) >= 10 and len(phone) <= 14:
                return f"+{phone}"
            return None
    
    def process_numbers(self) -> tuple:
        """
        Process all phone numbers in CSV.
        
        Returns:
            Tuple of (valid_numbers, invalid_numbers)
        """
        if self.df is None:
            logger.error("CSV not loaded. Call load_csv() first.")
            return [], []
        
        for idx, row in self.df.iterrows():
            raw_phone = row.get(self.phone_column)
            formatted_phone = self.validate_phone_number(raw_phone)
            
            if formatted_phone:
                self.valid_numbers.append({
                    'index': idx,
                    'original': raw_phone,
                    'formatted': formatted_phone,
                    'name': row.get('name', '')
                })
            else:
                self.invalid_numbers.append({
                    'index': idx,
                    'original': raw_phone,
                    'reason': 'Invalid format'
                })
        
        logger.info(f"Processed {len(self.valid_numbers)} valid, {len(self.invalid_numbers)} invalid numbers")
        return self.valid_numbers, self.invalid_numbers
    
    def export_results(self, output_path: str = 'call_results.csv'):
        """Export processing results to CSV."""
        results = []
        
        for number in self.valid_numbers:
            results.append({
                'phone_number': number['formatted'],
                'original_number': number['original'],
                'name': number['name'],
                'status': 'Valid'
            })
        
        for number in self.invalid_numbers:
            results.append({
                'phone_number': '',
                'original_number': number['original'],
                'name': '',
                'status': f"Invalid - {number['reason']}"
            })
        
        results_df = pd.DataFrame(results)
        results_df.to_csv(output_path, index=False)
        logger.info(f"Exported results to {output_path}")