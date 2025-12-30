"""Run NICEIC scraper with a sample postcode"""

from scraper_niceic import NICEICElectricianScraper

# Test postcode
postcode = 'SW1A 1AA'

print("="*70)
print("NICEIC ELECTRICIAN SCRAPER")
print("="*70)
print(f"Postcode: {postcode}")
print("Source: https://niceic.com/browse-tradespeople/")
print("="*70)
print()

scraper = NICEICElectricianScraper(headless=True)

try:
    # Search NICEIC
    results = scraper.search_niceic(postcode)
    scraper.results = results
    
    if results:
        print(f"\n{'='*70}")
        print(f"SUCCESS! Found {len(results)} NICEIC-certified electricians")
        print(f"{'='*70}")
        
        print("\nFirst 5 results:")
        for i, biz in enumerate(results[:5], 1):
            print(f"\n{i}. {biz['business_name']}")
            if 'phone' in biz and biz['phone']:
                print(f"   Phone: {biz['phone']}")
            if 'address' in biz and biz['address']:
                print(f"   Address: {biz['address'][:70]}...")
            if 'email' in biz and biz['email']:
                print(f"   Email: {biz['email']}")
            if 'website' in biz and biz['website']:
                print(f"   Website: {biz['website']}")
            if 'distance_miles' in biz:
                print(f"   Distance: {biz['distance_miles']} miles")
            if 'schemes' in biz:
                schemes = biz['schemes'].split(' | ')[:2]  # First 2 schemes
                print(f"   Schemes: {', '.join(schemes)}")
            print(f"   Verified: NICEIC Certified")
        
        # Save to CSV
        filename = scraper.save_to_csv('niceic_results.csv')
        scraper.print_summary()
        
        print(f"\n[+] Saved to: {filename}")
    else:
        print("\n[!] No results found. Please check:")
        print("  - Is the postcode valid?")
        print("  - Is the NICEIC website accessible?")

finally:
    scraper.close()
    print("\n[+] Done!")

