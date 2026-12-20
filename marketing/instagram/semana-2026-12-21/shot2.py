"""python3 shot2.py arquivo.html W H prefixo [escala] -> prefixo-N.(png|jpg) para cada .s"""
import sys, os
from playwright.sync_api import sync_playwright
from PIL import Image
html, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=sc)
    pg.goto('file://' + os.path.abspath(html)); pg.wait_for_timeout(900)
    for i, e in enumerate(pg.locator(sys.argv[6] if len(sys.argv)>6 else 'body > .s').all(), 1):
        png = f'{out}-{i}.png'; e.screenshot(path=png)
        if sc == 1:
            Image.open(png).convert('RGB').save(f'{out}-{i}.jpg', quality=92); os.remove(png); print(f'{out}-{i}.jpg')
        else: print(png)
    b.close()
