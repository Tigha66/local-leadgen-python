import openai
import os

class AIWebsiteBuilder:
    def __init__(self, api_key):
        openai.api_key = api_key

    def generate_business_description(self, business):
        prompt = f"""Write a professional website description for: {business['name']}, Category: {business.get('category', 'Local Business')}, Location: {business.get('address', 'Local Area')}"""
        
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Expert copywriter for local business websites."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content

    def generate_color_scheme(self, business):
        colors = {
            'plumber': ['#3498DB', '#2C3E50', '#ECF0F1'],
            'dentist': ['#3498DB', '#27AE60', '#ECF0F1'],
            'restaurant': ['#E67E22', '#2C3E50', '#ECF0F1'],
            'salon': ['#9B59B6', '#E91E63', '#ECF0F1'],
            'lawyer': ['#2C3E50', '#7F8C8D', '#ECF0F1'],
        }
        category = business.get('category', '').lower()
        for key, c in colors.items():
            if key in category:
                return c
        return colors['plumber']  # default

    def generate_website_html(self, business, color_scheme):
        primary, secondary, background = color_scheme
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{business['name']} | Local Business</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-white text-gray-800">
    <nav class="bg-gradient-to-r from-blue-600 to-blue-700 text-white py-4">
        <div class="max-w-6xl mx-auto px-6">
            <span class="text-xl font-bold">{business['name']}</span>
        </div>
    </nav>
    <section class="bg-gradient-to-r from-blue-600 to-blue-700 text-white py-16 text-center">
        <h1 class="text-4xl font-bold mb-4">Premium Services in Your Area</h1>
        <p class="text-xl">Professional {business.get('category', 'business')} services</p>
    </section>
    <section class="py-12">
        <div class="max-w-4xl mx-auto px-6">
            <h2 class="text-2xl font-bold text-center mb-8">Our Services</h2>
            <div class="grid md:grid-cols-3 gap-6">
                <div class="p-4 border rounded-lg"><h3 class="font-bold">Professional Service</h3></div>
                <div class="p-4 border rounded-lg"><h3 class="font-bold">Quality Work</h3></div>
                <div class="p-4 border rounded-lg"><h3 class="font-bold">Customer Satisfaction</h3></div>
            </div>
        </div>
    </section>
    <section class="bg-gray-100 py-12 text-center">
        <h2 class="text-2xl font-bold mb-4">Contact Us</h2>
        <p>📍 {business.get('address', 'Your Location')}</p>
        <p>📞 {business.get('phone', '(555) 123-4567')}</p>
    </section>
    <footer class="bg-gray-800 text-gray-400 py-6 text-center">
        <p>© 2026 {business['name']}</p>
    </footer>
</body>
</html>"""
        return html

    def save_website_preview(self, business, html_content):
        os.makedirs(f"generated_sites/{business['name'].replace(' ', '_')}", exist_ok=True)
        filename = f"generated_sites/{business['name'].replace(' ', '_')}/index.html"
        with open(filename, 'w') as f:
            f.write(html_content)
        return {'html_path': filename, 'preview_url': filename}

    def build_for_lead(self, business):
        print(f"🎨 Building website for {business['name']}...")
        ai_content = self.generate_business_description(business)
        colors = self.generate_color_scheme(business)
        html = self.generate_website_html(business, colors)
        preview = self.save_website_preview(business, html)
        return {'business': business, 'ai_content': ai_content, 'html': html, 'preview': preview}
