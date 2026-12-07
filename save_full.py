import json
from PIL import Image
from web.server import parse_layers
from core.pipeline import render_layers

payload = json.loads('''[{"name":"Layer 1","visible":true,"mode":"pure","chain":[{"effect":"distortion","params":{"blend":0.6,"gain":32.37,"mix":0.05}}],"mask":null},{"name":"Layer 2","visible":true,"mode":"pure","chain":[{"effect":"delay","params":{"delay_samples":12933,"feedback":0.85,"mix":0.38}}],"mask":null},{"name":"Layer 3","visible":true,"mode":"pure","chain":[{"effect":"echo","params":{"decay":0.95,"delay_samples":345,"mix":0.24,"num_echoes":15}}],"mask":null}]''')
layers = parse_layers(payload)
img = Image.open("test images/gjg.png")
image, ok, message = render_layers(img, layers)
if ok:
    image.save("out_full.png")