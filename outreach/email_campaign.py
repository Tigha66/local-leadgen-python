import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import random
from datetime import datetime
import csv
import os

class OutreachAutomator:
    def __init__(self, smtp_settings):
        self.smtp_server = smtp_settings['server']
        self.smtp_port = smtp_settings['port']
        self.username = smtp_settings['username']
        self.password = smtp_settings['password']
        self.from_name = smtp_settings.get('from_name', 'Local Website Services')
        self.from_email = smtp_settings['from_email']
        self.tracking_file = 'outreach_tracking.csv'
        self._init_tracking()

    def _init_tracking(self):
        if not os.path.exists(self.tracking_file):
            with open(self.tracking_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['business_name', 'email', 'phone', 'date_sent', 'status', 'response_date', 'converted'])

    def create_outreach_email(self, lead, website_preview):
        subject = f"Website Preview for {lead['name']}"
        
        body = f"""
        <html><body>
        <h1>Your Website is Ready!</h1>
        <p>Hi {lead['name']} team,</p>
        <p>I noticed that your business doesn't have a website yet.</p>
        <p>I took the liberty of creating a professional website preview:</p>
        <a href="{website_preview['preview_url']}">View Your Website Preview</a>
        
        <h3>Special Launch Offer</h3>
        <p>For just <strong>$299</strong> (normally $499), we'll launch this website live on your domain.</p>
        
        <p>The preview link will expire in 7 days.</p>
        <p>Best regards,<br>{self.from_name}</p>
        </body></html>
        """
        return subject, body

    def send_email(self, to_email, subject, body):
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{self.from_name} <{self.from_email}>"
        msg['To'] = to_email
        msg.attach(MIMEText(body, 'html'))
        
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.username, self.password)
            server.send_message(msg)
            server.quit()
            return True
        except Exception as e:
            print(f"Email send failed: {e}")
            return False

    def track_outreach(self, lead, status='sent'):
        with open(self.tracking_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                lead['name'],
                lead.get('email', ''),
                lead.get('phone', ''),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                status, '', False
            ])

    def run_campaign(self, leads, website_previews):
        results = {'sent': 0, 'failed': 0, 'total': len(leads)}
        
        for lead in leads:
            if lead['name'] not in website_previews:
                continue
            preview = website_previews[lead['name']]
            subject, body = self.create_outreach_email(lead, preview)
            
            success = self.send_email(lead.get('email'), subject, body)
            if success:
                results['sent'] += 1
                status = 'sent'
            else:
                results['failed'] += 1
                status = 'failed'
            
            self.track_outreach(lead, status)
            time.sleep(random.uniform(60, 180))
        
        return results
