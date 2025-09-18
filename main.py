import logging
import time
from src.scraper import GoogleMapsScraper
from src.data_processor import DataProcessor
from src.exporter import DataExporter
from config import settings

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Google Maps scraper")
    
    all_businesses = []
    
    # Initialize scraper
    scraper = GoogleMapsScraper(headless=True)
    
    try:
        # Scrape for each location
        for location in settings.LOCATIONS:
            logger.info(f"Scraping {settings.INDUSTRY} in {location}")
            
            businesses = scraper.search_businesses(
                settings.INDUSTRY, 
                location, 
                max_results=settings.MAX_RESULTS // len(settings.LOCATIONS)
            )
            
            all_businesses.extend(businesses)
            logger.info(f"Found {len(businesses)} businesses in {location}")
            
            # Be polite between locations
            time.sleep(5)
        
        # Process data
        processor = DataProcessor()
        processed_data = processor.process_data(all_businesses)
        
        # Export data
        exporter = DataExporter()
        output_file = exporter.export_data(
            processed_data, 
            format_type=settings.OUTPUT_FORMAT, 
            filename=settings.OUTPUT_FILENAME
        )
        
        logger.info(f"Successfully exported {len(processed_data)} businesses to {output_file}")
        
    except Exception as e:
        logger.error(f"Error during scraping: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    main()