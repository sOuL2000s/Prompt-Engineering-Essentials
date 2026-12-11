import os
from PIL import Image, ImageDraw

def create_ico():
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([16, 16, 240, 240], radius=50, fill='#0f172a', outline='#38bdf8', width=2)
    shield_points = [(128, 50), (205, 70), (205, 140), (128, 205), (51, 140), (51, 70)]
    draw.polygon(shield_points, fill='#0284c7', outline='#ffffff', width=3)
    inner_shield = [(128, 65), (190, 80), (190, 135), (128, 190), (66, 135), (66, 80)]
    draw.polygon(inner_shield, fill='#0f172a')
    bolt = [(145, 75), (95, 140), (132, 140), (120, 195), (175, 125), (138, 125)]
    draw.polygon(bolt, fill='#f97316', outline='#ffffff', width=2)
    
    out_path = os.path.join(os.getcwd(), 'app.ico')
    img.save(out_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
    print(f"Successfully generated app.ico at {out_path}")

if __name__ == "__main__":
    create_ico()
