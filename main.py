import os
import json
from datetime import datetime
from dotenv import load_dotenv

from scrapers.google_maps_scraper import GoogleMapsLeadScraper
from website_generator.ai_website_builder import AIWebsiteBuilder
from outreach.email_campaign import OutreachAutomator
from tracking.conversion_tracker import ConversionTracker

load_dotenv()

class LocalLeadGenSystem:
    def __init__(self):
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.smtp_settings = {
            'server': os.getenv('SMTP_SERVER'),
            'port': int(os.getenv('SMTP_PORT', 587)),
            'username': os.getenv('SMTP_USERNAME'),
            'password': os.getenv('SMTP_PASSWORD'),
            'from_name': os.getenv('FROM_NAME'),
            'from_email': os.getenv('FROM_EMAIL')
        }
        self.scraper = None
        self.website_builder = AIWebsiteBuilder(self.openai_key)
        self.outreach = OutreachAutomator(self.smtp_settings)
        self.tracker = ConversionTracker()

    def run(self, location, niche=None, max_leads=20):
        print("="*60)
        print("🚀 LOCAL BUSINESS LEAD GENERATION SYSTEM")
        print("="*60)
        
        # Step 1: Scrape leads
        print(f"\n📊 STEP 1: Scraping leads in {location}")
        self.scraper = GoogleMapsLeadScraper(location, niche)
        leads = self.scraper.run()
        
        if not leads:
            print("❌ No leads found!")
            return
        
        leads = leads[:max_leads]
        print(f"✅ Processing top {len(leads)} leads")
        
        # Step 2: Generate websites
        print(f"\n🎨 STEP 2: Generating AI websites")
        website_previews = {}
        for i, lead in enumerate(leads, 1):
            print(f" [{i}/{len(leads)}] Building for {lead['name']}...")
            try:
                result = self.website_builder.build_for_lead(lead)
                website_previews[lead['name']] = result['preview']
                print(f" ✅ Website generated")
            except Exception as e:
                print(f" ❌ Failed: {e}")
        
        # Step 3: Automated outreach
        print(f"\n📧 STEP 3: Starting outreach campaign")
        results = self.outreach.run_campaign(leads, website_previews)
        
        print(f"\n📊 Campaign Results:")
        print(f" ✅ Sent: {results['sent']}")
        print(f" ❌ Failed: {results['failed']}")
        print(f" 📈 Total: {results['total']}")
        
        # Save session
        session_data = {
            'timestamp': datetime.now().isoformat(),
            'location': location,
            'niche': niche,
            'leads_found': len(leads),
            'websites_generated': len(website_previews),
            'outreach_results': results
        }
        
        with open(f'session_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json', 'w') as f:
            json.dump(session_data, f, indent=2)
        
        print(f"\n✨ Session complete!")
        return leads, website_previews, results

if __name__ == "__main__":
    LOCATION = "London, UK"
    NICHE = "plumbers"
    MAX_LEADS = 10
    
    system = LocalLeadGenSystem()
    leads, websites, results = system.run(LOCATION, NICHE, MAX_LEADS)
