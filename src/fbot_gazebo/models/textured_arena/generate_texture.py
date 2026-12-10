import numpy as np
from PIL import Image

rng = np.random.default_rng(7)
blocks = rng.integers(40, 220, size=(128, 128, 3), dtype=np.uint8)
img = np.kron(blocks, np.ones((16, 16, 1), dtype=np.uint8))
Image.fromarray(img).save('materials/textures/floor.png')