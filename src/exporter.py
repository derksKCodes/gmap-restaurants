import pandas as pd
import os
from datetime import datetime

class DataExporter:
    def __init__(self, output_dir="outputs"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def export_data(self, df, format_type="csv", filename=None):
        """Export data to specified format"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"business_data_{timestamp}"
        
        filepath = os.path.join(self.output_dir, filename)
        
        if format_type.lower() == "csv":
            filepath += ".csv"
            df.to_csv(filepath, index=False)
        elif format_type.lower() in ["excel", "xlsx"]:
            filepath += ".xlsx"
            df.to_excel(filepath, index=False)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
        
        return filepath