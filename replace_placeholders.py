import re

with open('templates/venue-overview-coordinator.html', 'r', encoding='utf-8') as f:
    html = f.read()

d = {
    "A Block Seminar Hall": "a_block_seminar_hall.jpg",
    "B Block Seminar Hall": "b_block_seminar_hall.jpg",
    "C Block Seminar Hall": "c_block_seminar_hall.jpg",
    "D Block Seminar Hall": "d_block_seminar_hall.jpg",
    "H Block Seminar Halls": "h_block_seminar_halls.jpg",
    "G Block – Placement Cells (G1 & G2)": "g_block__placement_cells_g1_and_g2.jpg",
    "Manas Auditorium (D Block)": "manas_auditorium_d_block.jpg",
    "Aarambh Auditorium (B Block)": "aarambh_auditorium_b_block.jpg",
    "TEDx Auditorium (E Block)": "tedx_auditorium_e_block.jpg",
    "A Block Lawn (Open Auditorium)": "a_block_lawn_open_auditorium.jpg",
    "APJ Abdul Kalam Auditorium": "apj_abdul_kalam_auditorium.jpg",
    "A Block – Computer Labs": "a_block__computer_labs.jpg",
    "B Block – Pharmacy Labs": "b_block__pharmacy_labs.jpg",
    "C Block – Civil Engineering Labs": "c_block__civil_engineering_labs.jpg",
    "D Block – First Year Labs": "d_block__first_year_labs.jpg",
    "E Block – Electrical & Electronics Labs": "e_block__electrical_and_electronics_labs.jpg",
    "H Block – Engineering & Management Labs": "h_block__engineering_and_management_labs.jpg"
}

for title, fname in d.items():
    pattern = r'<div class="img-placeholder">Image Placeholder</div>\s*<div class="card-content">\s*<h3>' + re.escape(title) + r'</h3>'
    replacement = f'<img class="card-img" src="{{{{ url_for(\'static\', filename=\'images/venues/{fname}\') }}}}" alt="{title}">\n          <div class="card-content">\n            <h3>{title}</h3>'
    html = re.sub(pattern, replacement, html, count=1)

with open('templates/venue-overview-coordinator.html', 'w', encoding='utf-8') as f:
    f.write(html)
