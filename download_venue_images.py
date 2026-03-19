import os
import requests
from duckduckgo_search import DDGS
from time import sleep

os.makedirs("static/images/venues", exist_ok=True)

# Precise queries targeting actual Anurag University sites/images
queries = {
    "a_block_seminar_hall.jpg": "site:anurag.edu.in seminar hall",
    "b_block_seminar_hall.jpg": "Anurag University B Block seminar hall",
    "c_block_seminar_hall.jpg": "site:anurag.edu.in C Block",
    "d_block_seminar_hall.jpg": "Anurag University D Block",
    "h_block_seminar_halls.jpg": "Anurag University H Block building",
    "g_block__placement_cells_g1_and_g2.jpg": "Anurag University placement cell site:anurag.edu.in",
    "manas_auditorium_d_block.jpg": "Anurag University Manas Auditorium site:anurag.edu.in",
    "aarambh_auditorium_b_block.jpg": "Anurag University Aarambh Auditorium",
    "tedx_auditorium_e_block.jpg": "TEDxAnuragU auditorium",
    "a_block_lawn_open_auditorium.jpg": "Anurag University campus lawn site:anurag.edu.in",
    "apj_abdul_kalam_auditorium.jpg": "site:anurag.edu.in auditorium",
    "a_block__computer_labs.jpg": "Anurag University computer lab site:anurag.edu.in",
    "b_block__pharmacy_labs.jpg": "Anurag University Pharmacy lab site:anurag.edu.in",
    "c_block__civil_engineering_labs.jpg": "Anurag University civil engineering lab",
    "d_block__first_year_labs.jpg": "Anurag University physics chemistry lab",
    "e_block__electrical_and_electronics_labs.jpg": "Anurag University EEE lab",
    "h_block__engineering_and_management_labs.jpg": "Anurag University management building"
}

from itertools import islice

def download_image(filename, query):
    path = os.path.join("static/images/venues", filename)
    print(f"Searching for {query}...")
    try:
        ddgs = DDGS()
        results = list(islice(ddgs.images(query, safesearch="off", max_results=8), 8))
        for res in results:
            url = res['image']
            try:
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                r = requests.get(url, timeout=5, headers=headers)
                if r.status_code == 200:
                    with open(path, "wb") as f:
                        f.write(r.content)
                    print(f"Saved {filename} from {url}")
                    return
            except Exception as e:
                continue
    except Exception as e:
        print(f"Search failed for {query}: {e}")
    sleep(1.5)

for filename, query in queries.items():
    download_image(filename, query)
