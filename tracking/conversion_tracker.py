import csv
from datetime import datetime

class ConversionTracker:
    def __init__(self):
        self.file = 'conversion_tracker.csv'
    
    def track(self, lead_id, event_type, details=''):
        with open(self.file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().isoformat(),
                lead_id,
                event_type,
                details
            ])
    
    def get_stats(self):
        # Simple stats - can be expanded
        return {'tracked': True}
