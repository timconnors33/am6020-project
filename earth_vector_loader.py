# https://pythongis.org/part2/chapter-06/nb/01-geodataframe.html

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw
import matplotlib.image as img
import math

class Box:
    def __init__(self, x_start, x_end, y_start, y_end, is_coastline = False):
        self.x_start = x_start
        self.x_end = x_end
        self.y_start = y_start
        self.y_end = y_end
        self.is_coastline = is_coastline

data = gpd.read_file('d40c1024-82b3-418a-91cd-685c1824aafa.gdb')

print(type(data))
print(data.head())
print(data.info())

def count_coastline(image, x_min, x_max, y_min, y_max, coastline_rgb):
    
    image = image.convert('RGB')                
    image = crop_image(image, x_min, x_max, y_min, y_max)

    image_array = np.array(image)
    coastline_y, coastline_x, coastline_rgb = np.where(image_array == coastline_rgb)

    coastline_x = coastline_x.reshape(-1, 1)
    coastline_y = coastline_y.reshape(-1, 1)
    coastline_coords = np.concatenate((coastline_x, coastline_y), axis = 1)
    coastline_coords = list(map(tuple, coastline_coords))
    coastline_coords = sorted(tuple(set(coastline_coords)))

    return coastline_coords.__len__()

def is_coastline(image, background_color):
     image_array = np.array(image)
     if np.any(image_array != background_color) and np.any(image_array == background_color):
         return True
     return False

def compute_fractal_dimension(image, box_divisor, background_color):
    image = image.convert('RGB')
    boxes = []
    box_side_length_pixels = image.width / box_divisor
    box_count = box_divisor ** 2
    axis_box_count = box_divisor
    coastline_box_count = 0
    for y in range(axis_box_count):
        y_start = (y % axis_box_count) * box_side_length_pixels
        y_end = y_start + box_side_length_pixels - 1
        for x in range(axis_box_count):     
            x_start = (x % axis_box_count) * box_side_length_pixels
            x_end = x_start + box_side_length_pixels - 1
            box_image = crop_image(image, x_start, x_end, y_start, y_end)
            contains_coastline = is_coastline(box_image, background_color)
            if contains_coastline:
                coastline_box_count += 1
            boxes.append(Box(x_start, x_end, y_start, y_end, contains_coastline))

    draw = ImageDraw.Draw(image, "RGBA")
    for box in boxes:
        draw.rectangle(((box.x_start, box.y_start),(box.x_end, box.y_end)), outline = (0, 0, 0, 127))
        if box.is_coastline:
            draw.rectangle(((box.x_start, box.y_start),(box.x_end, box.y_end)), fill = (0, 0, 0, 127))
    image.save(f'./ireland-coastline-overlays/ireland_coastline_overlay{box_divisor ** 2}.png')
    image_array = np.array(image)

    fractal_dimension = -1 * (math.log(coastline_box_count) / math.log(1 / box_side_length_pixels))
    return boxes, fractal_dimension


# coastline paradox, modern research, conclusion


def crop_image(image, x_min, x_max, y_min, y_max):
    image = image.crop((x_min, y_min, x_max, y_max))
    return image

data.plot(linewidth=1, color='black')

plt.axis('off')
plt.savefig('ireland_coastline.png', dpi=600)
image = Image.open('ireland_coastline.png')
difference = image.width - image.height
image = image.crop((difference / 2, 0, image.width - difference / 2, image.height))
image.save('ireland_coastline_processed.png')

print(count_coastline(image, 0, image.width, 0, image.height, [0, 0, 0]))
print(count_coastline(image, 0, image.width, 0, image.height / 2, [0, 0, 0]))
print(count_coastline(image, 0, image.width, image.height / 2, image.height, [0, 0, 0]))

box_count_to_fractal_dimension = {}

for i in range(1, 10):
    boxes, fractal_dimension = compute_fractal_dimension(image, i, (255, 255, 255))
    box_count_to_fractal_dimension[len(boxes)] = fractal_dimension

box_counts = list(box_count_to_fractal_dimension.keys())
fractal_dimensions = list(box_count_to_fractal_dimension.values())
plt.plot(box_counts, fractal_dimensions)
plt.show()