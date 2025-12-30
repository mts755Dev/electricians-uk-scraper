╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║              🔌 NICEIC ELECTRICIAN SCRAPER 🔌                      ║
║                                                                    ║
║         Official UK Certified Electrician Data Scraper             ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝

📋 PROJECT OVERVIEW:

This scraper extracts NICEIC-certified electrician data from the 
official UK certification body:

✅ https://www.niceic.com/browse-tradespeople/

All electricians are verified, certified, and insured professionals.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 PROJECT FILES:

Core Scripts:
  ✅ scraper_niceic.py         - Main NICEIC scraper
  ✅ streamlit_app.py          - Web UI for bulk scraping
  ✅ run_scraper_niceic.py     - CLI script with sample postcode

Configuration:
  ✅ requirements.txt          - Python dependencies
  ✅ sample_postcodes.csv      - Sample UK postcodes for testing

Utilities:
  ✅ remove_duplicates.py      - CSV duplicate remover

Documentation:
  ✅ README.txt                - This file (quick overview)
  ✅ README_STREAMLIT.txt      - Streamlit web UI guide
  ✅ README_NICEIC.txt         - Core scraper documentation
  ✅ RUN_STREAMLIT.txt         - Quick start for web UI

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 QUICK START - TWO OPTIONS:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTION 1: WEB INTERFACE (RECOMMENDED FOR BULK SCRAPING) 🌐

1. Install dependencies:
   pip install -r requirements.txt

2. Run Streamlit app:
   streamlit run streamlit_app.py

3. Use web interface:
   - Upload CSV with postcodes
   - Watch live results
   - Download as CSV/Excel

📖 Read: RUN_STREAMLIT.txt for detailed guide

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTION 2: COMMAND LINE (QUICK SINGLE POSTCODE) ⌨️

1. Install dependencies:
   pip install -r requirements.txt

2. Run the scraper:
   python run_scraper_niceic.py

3. Check results:
   - View output in console
   - Check niceic_results.csv for data

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 DATA EXTRACTED:

✅ Business Name
✅ Phone Number
✅ Email Address
✅ Physical Address
✅ Website URL
✅ NICEIC Registration Number
✅ Services/Specializations
✅ Certification Status

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 FEATURES:

✅ NICEIC Official Source (certified electricians only)
✅ Web Interface (Streamlit UI for bulk scraping)
✅ Bulk Processing (upload CSV with multiple postcodes)
✅ No File Size Limit (supports millions of rows)
✅ Live Results (real-time updates as data is scraped)
✅ Dynamic Pagination (scrapes ALL pages automatically)
✅ Background Scraping (headless browser mode)
✅ Duplicate Removal (automatic deduplication)
✅ Multiple Export Formats (CSV & Excel)
✅ Download Results (directly from web interface)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 USAGE EXAMPLE:

from scraper_niceic import NICEICElectricianScraper

# Create scraper
scraper = NICEICElectricianScraper(headless=False)

# Search by postcode
results = scraper.search_niceic('SW1A 1AA')

# Save to CSV
scraper.results = results
scraper.save_to_csv('my_results.csv')

# Close browser
scraper.close()

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📞 FOR MORE DETAILS:

Read: README_NICEIC.txt (comprehensive documentation)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ READY TO USE! Just run: python run_scraper_niceic.py

