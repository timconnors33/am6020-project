# https://pythongis.org/part2/chapter-06/nb/01-geodataframe.html

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw
import math
import random

random.seed(41)

class Box:
    def __init__(self, x_start, x_end, y_start, y_end, is_coastline = False):
        self.x_start = x_start
        self.x_end = x_end
        self.y_start = y_start
        self.y_end = y_end
        self.is_coastline = is_coastline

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

def draw_grid_square(draw, is_coastline, x_start, x_end, y_start, y_end):
    draw.rectangle(((x_start, y_start),(x_end, y_end)), outline = (0, 0, 0, 127))
    if is_coastline:
        draw.rectangle(((x_start, y_start),(x_end, y_end)), fill = (0, 0, 0, 127))

def compute_fractal_dimension(image, box_divisor, background_color, offset):
    image = image.convert('RGB')
    boxes = []
    box_side_length_pixels = image.width / box_divisor
    box_side_length_pixels = int(box_side_length_pixels)
    box_count = box_divisor ** 2
    axis_box_count = box_divisor
    coastline_box_count = 0
    for y in range(axis_box_count):
        y_start = (y % axis_box_count) * box_side_length_pixels + offset
        y_end = (y_start + box_side_length_pixels - 1) % image.width
        for x in range(axis_box_count):     
            x_start = (x % axis_box_count) * box_side_length_pixels + offset
            x_end = (x_start + box_side_length_pixels - 1) % image.width
            box_image = crop_image(image, x_start, x_end, y_start, y_end, box_side_length_pixels)
            #box_image.save(f'./ireland-coastline-overlays/ireland_coastline_overlay{box_divisor ** 2}_box{x},{y}.png')
            contains_coastline = is_coastline(box_image, background_color)
            if contains_coastline:
                coastline_box_count += 1
            boxes.append(Box(x_start, x_end, y_start, y_end, contains_coastline))

    draw = ImageDraw.Draw(image, "RGBA")
    for box in boxes:
        if box.x_start > box.x_end or box.y_start > box.y_end:
            if box.x_start > box.x_end and box.y_start > box.y_end:
                # top left
                draw_grid_square(draw, box.is_coastline, 0, box.x_end, 0, box.y_end)
                # top right
                draw_grid_square(draw, box.is_coastline, box.x_start, image.width, 0, box.y_end)
                # bottom left
                draw_grid_square(draw, box.is_coastline, 0, box.x_end, box.y_start, image.height)
                # bottom right
                draw_grid_square(draw, box.is_coastline, box.x_start, image.width, box.y_start, image.height)
            elif box.x_start > box.x_end:
                # left
                draw_grid_square(draw, box.is_coastline, 0, box.x_end, box.y_start, box.y_end)
                # right
                draw_grid_square(draw, box.is_coastline, box.x_start, image.width, box.y_start, box.y_end)
            else:
                # top
                draw_grid_square(draw, box.is_coastline, box.x_start, box.x_end, 0, box.y_end)
                # bottom
                draw_grid_square(draw, box.is_coastline, box.x_start, box.x_end, box.y_start, image.height)

        else:
            draw_grid_square(draw, box.is_coastline, box.x_start, box.x_end, box.y_start, box.y_end)
    image.save(f'./ireland-coastline-overlays/ireland_coastline_overlay{box_divisor ** 2}_offset{offset}.png')
    image_array = np.array(image)

    coastline_box_count = coastline_box_count
    box_side_length_pixels

    #print(f'Box count {box_count}')
    return boxes, coastline_box_count, box_side_length_pixels


# coastline paradox, modern research, conclusion


def crop_image(image, x_min, x_max, y_min, y_max, side_length_px):
    if x_min > x_max or y_min > y_max:
        cropped_image = Image.new("RGB", (side_length_px, side_length_px), 'white')
        if x_min > x_max and y_min > y_max:
            bottom_right = image.crop((x_min, y_min, image.width, image.height))
            bottom_left = image.crop((0, y_min, x_max, image.height))
            top_right = image.crop((x_min, 0, image.width, y_max))
            top_left = image.crop((0, 0, x_max, y_max))

            cropped_image.paste(top_left, (0,0))
            cropped_image.paste(top_right, (top_left.width, 0))
            cropped_image.paste(bottom_left, (0, top_left.height))
            cropped_image.paste(bottom_right, (bottom_left.width, top_right.height))
        elif x_min > x_max:
            left = image.crop((0, y_min, x_max, y_max))
            right = image.crop((x_min, y_min, image.width, y_max))
            cropped_image.paste(left, (0,0))
            cropped_image.paste(right, (left.width, 0))
        else:
            top = image.crop((x_min, 0,  x_max, y_max))
            bottom = image.crop((x_min, y_min, x_max, image.height))

            cropped_image.paste(top, (0,0))
            cropped_image.paste(bottom, (0, top.height))
    else:
        cropped_image = image.crop((x_min, y_min, x_max, y_max))
    return cropped_image

image = Image.open('ireland_coastline.png')
difference = image.width - image.height
image = image.crop((difference / 2, 0, image.width - difference / 2, image.height))
image.save('ireland_coastline_processed.png')

""" print(count_coastline(image, 0, image.width, 0, image.height, [0, 0, 0]))
print(count_coastline(image, 0, image.width, 0, image.height / 2, [0, 0, 0]))
print(count_coastline(image, 0, image.width, image.height / 2, image.height, [0, 0, 0])) """

side_length_to_fractal_dimension = {}
side_length_to_coastline_count = {}

grid_offset_samples = 1

for i in range(1, 500):
    total_coastline_boxes = 0
    average_coastline_boxes = 0
    if image.width % i == 0:
        print(f"current i value: {i}")
        for j in range(grid_offset_samples):
            if j == 0:
                offset = 0
            else:
                offset = random.randint(0, int(image.width / i))
            print(f'offset: {offset}')
            boxes, coastline_count, side_length = compute_fractal_dimension(image, i, (255, 255, 255), offset)
            print(f'coastline count: {coastline_count}')
            total_coastline_boxes += coastline_count
        average_coastline_boxes = total_coastline_boxes / grid_offset_samples
        side_length_to_coastline_count[side_length] = average_coastline_boxes

#box_counts = list(box_count_to_fractal_dimension.keys())
#print(box_counts)
#fractal_dimensions = list(box_count_to_fractal_dimension.values())
print(len(list(side_length_to_coastline_count.keys())))

fit_lower_px = 2
fit_higher_px = 50
fit_range = {k:v for k,v in side_length_to_coastline_count.items() if k >= fit_lower_px and k <= fit_higher_px}
nums = list(fit_range.values())
nums = [math.log(i) for i in nums]

denoms = list(fit_range.keys())
denoms = [math.log(1/i) for i in denoms]
print(len(denoms))
slope = np.polyfit(denoms, nums, 1)
trendline = np.poly1d(slope)
plt.scatter(denoms, nums)
plt.xlabel(r'$\log(1/\epsilon)$')
plt.ylabel(r'$\log(N_{\epsilon} (S))$')
plt.plot(denoms, trendline(denoms), color='red')
plt.title("Estimating the fractal dimension of Ireland's coastline via box-counting")

print(slope)
plt.show()