import re
import urllib.request
import xml.etree.ElementTree as ET
from flask import Flask, jsonify, render_template

app = Flask(__name__)

def fetch_release_notes():
    url = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    )
    with urllib.request.urlopen(req) as response:
        xml_data = response.read()
    
    root = ET.fromstring(xml_data)
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    
    entries = []
    for entry in root.findall('atom:entry', ns):
        title_el = entry.find('atom:title', ns)
        date = title_el.text if title_el is not None else ""
        
        link_el = entry.find('atom:link', ns)
        link = link_el.attrib.get('href', '') if link_el is not None else ""
        
        content_el = entry.find('atom:content', ns)
        content_html = content_el.text if content_el is not None else ""
        
        # Split html content into sub-updates by <h3>Type</h3>
        parts = re.split(r'<h3>(.*?)</h3>', content_html)
        sub_updates = []
        if len(parts) > 1:
            for i in range(1, len(parts), 2):
                update_type = parts[i].strip()
                update_desc = parts[i+1].strip() if i+1 < len(parts) else ""
                
                # Extract text for composition (tweet text)
                plain_text = re.sub(r'<[^>]+>', '', update_desc).strip()
                plain_text = re.sub(r'\s+', ' ', plain_text)
                
                sub_updates.append({
                    'type': update_type,
                    'html': update_desc,
                    'plain_text': plain_text
                })
        else:
            plain_text = re.sub(r'<[^>]+>', '', content_html).strip()
            plain_text = re.sub(r'\s+', ' ', plain_text)
            sub_updates.append({
                'type': 'Update',
                'html': content_html,
                'plain_text': plain_text
            })
            
        entries.append({
            'date': date,
            'link': link,
            'updates': sub_updates
        })
    return entries

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/release-notes')
def get_release_notes():
    try:
        notes = fetch_release_notes()
        return jsonify({'success': True, 'data': notes})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
