import numpy as np
from PIL import Image, ImageDraw

def rasterize(shapes, width, height):
    
    canvas = Image.new("L", (width,height), 0)
    draw = ImageDraw.Draw(canvas)
    
    for points in shapes:

        if len(points) >= 3:

            draw.polygon([(x * width, y *height) for x, y in points], fill = 255)
        
        return np.asarray(canvas, dtype = np.float32) / 255.0