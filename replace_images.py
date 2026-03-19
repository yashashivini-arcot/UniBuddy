import re
import os

file1 = r'c:\CRMS-project\templates\venue-overview.html'
file2 = r'c:\CRMS-project\templates\equipment-overview.html'

def fix_css(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    css_to_add = """    .card-img {
      width: 100%;
      height: 140px;
      object-fit: cover;
      display: block;
      border-bottom: 1px solid #2E241B;
      background: #181512;
      color: #8E7F72;
      font-size: 13px;
      line-height: 140px;
      text-align: center;
    }
"""
    if '.card-img' not in content:
        content = content.replace('.img-placeholder {', css_to_add + '\n    .img-placeholder {')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

fix_css(file1)
fix_css(file2)

# For venue-overview.html
with open(file1, 'r', encoding='utf-8') as f:
    v_content = f.read()

def repl_venue(match):
    title = match.group(2)
    filename = title.lower().replace(' ', '_').replace('–', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and').replace(',', '').replace('__', '_').strip('_') + ".jpg"
    img_tag = f'<img class="card-img" src="{{{{ url_for(\'static\', filename=\'images/venues/{filename}\') }}}}" alt="{title}">'
    return f'{img_tag}\n          <div class="card-content">\n            <h3>{title}</h3>'

v_content = re.sub(r'(<div class="img-placeholder">[^<]+</div>)\s*<div class="card-content">\s*<h3>([^<]+)</h3>', repl_venue, v_content)

with open(file1, 'w', encoding='utf-8') as f:
    f.write(v_content)

# For equipment-overview.html
with open(file2, 'r', encoding='utf-8') as f:
    e_content = f.read()

def repl_eq(match):
    title = match.group(2)
    filename = title.lower().replace(' ', '_').replace('–', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and').replace(',', '').replace('__', '_').strip('_') + ".jpg"
    img_tag = f'<img class="card-img" src="{{{{ url_for(\'static\', filename=\'images/equipment/{filename}\') }}}}" alt="{title}">'
    return f'{img_tag}\n          <div class="card-content">\n            <h3>{title}</h3>'

e_content = re.sub(r'(<div class="img-placeholder">[^<]+</div>)\s*<div class="card-content">\s*<h3>([^<]+)</h3>', repl_eq, e_content)

with open(file2, 'w', encoding='utf-8') as f:
    f.write(e_content)

print(f"Replaced {v_content.count('card-img')} venues and {e_content.count('card-img')} equipments.")
