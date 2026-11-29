import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw
import math
import random

# Ensure results are consistent from run to run
random.seed(41)

# Every box has its start and end coordinates index stored, as well whether or not
# it contains coastline. This is very useful for passing data between functions
# and rendering the box grid overlay.
class Box:
    def __init__(self, x_start, x_end, y_start, y_end, is_coastline = False):
        self.x_start = x_start
        self.x_end = x_end
        self.y_start = y_start
        self.y_end = y_end
        self.is_coastline = is_coastline

# This was a function used for testing purposes early on. It counts the amount of coastline pixels in the image.
#  It is not used in the final process.
def count_coastline(image, x_min, x_max, y_min, y_max, coastline_rgb):

    # Convert the image to RGB. In the original image, some of the coastline had opacity values, and this removes those values.
    image = image.convert('RGB')                
    image = crop_image(image, x_min, x_max, y_min, y_max)

    # Find the coastline by searching for all the pixels with the RGB value of the coastline
    image_array = np.array(image)
    coastline_y, coastline_x, coastline_rgb = np.where(image_array == coastline_rgb)

    # Combine the x and y values into a single tuple and then sort the tuple in ascending order
    coastline_x = coastline_x.reshape(-1, 1)
    coastline_y = coastline_y.reshape(-1, 1)
    coastline_coords = np.concatenate((coastline_x, coastline_y), axis = 1)
    coastline_coords = list(map(tuple, coastline_coords))
    coastline_coords = sorted(tuple(set(coastline_coords)))

    # The amount of coastline pixels will be equal to the length of the list of tuples
    return coastline_coords.__len__()

def is_coastline(image, background_color):
     image_array = np.array(image)
     # If and only if an image (box) contains both the background and the coastline colour, 
     # then it contains coastline
     if np.any(image_array != background_color) and np.any(image_array == background_color):
         return True
     return False

def draw_grid_square(draw, is_coastline, x_start, x_end, y_start, y_end):
    # All grid squares, regardless of their coastline value, are outlined in grey
    draw.rectangle(((x_start, y_start),(x_end, y_end)), outline = (0, 0, 0, 127))
    # Coastline squares are also overlaid in grey to visually distinguish them
    if is_coastline:
        draw.rectangle(((x_start, y_start),(x_end, y_end)), fill = (0, 0, 0, 127))

def compute_fractal_dimension(image, box_divisor, background_color, offset):
    # Ensure that there are no opacity values present in the image
    image = image.convert('RGB')
    boxes = []
    # Each box side will be split into length determined by the image width divided by the box divisor
    box_side_length_pixels = image.width / box_divisor
    box_side_length_pixels = int(box_side_length_pixels)
    # Each axis will have a box count equal to the divisor
    axis_box_count = box_divisor
    coastline_box_count = 0
    for y in range(axis_box_count):
        # Take the remainder of y / axis_box_count to ensure there is no overflow. The starting coordinate for a box on an axis
        # will be multiplied by the box side length. Add the offset for when the grid is shifted.
        y_start = (y % axis_box_count) * box_side_length_pixels + offset
        # Subtract by 1 to account for images being 0-indexed. We take the remainder after dividing by image.width
        # to accound for situations in which the box wraps around (when the grid is offset).
        y_end = (y_start + box_side_length_pixels - 1) % image.width
        for x in range(axis_box_count):     
            # Repeat the same method for the x-axis
            x_start = (x % axis_box_count) * box_side_length_pixels + offset
            x_end = (x_start + box_side_length_pixels - 1) % image.width
            # Our crop_image function handles cases in which the box wraps around, so we don't need to account for that
            # within this function.
            box_image = crop_image(image, x_start, x_end, y_start, y_end, box_side_length_pixels)
            # This line of code is useful for debugging, but we don't want it enabled normally.
            # box_image.save(f'./ireland-coastline-overlays/ireland_coastline_overlay{box_divisor ** 2}_box{x},{y}.png')
            contains_coastline = is_coastline(box_image, background_color)
            if contains_coastline:
                coastline_box_count += 1
            # Append the resulting box to our list of boxes
            boxes.append(Box(x_start, x_end, y_start, y_end, contains_coastline))

    # Draw a transparent layer over the flat image for our grid
    draw = ImageDraw.Draw(image, "RGBA")
    for box in boxes:
        # In order to draw the overlay grid and grey coastline boxes, we need to consider 4 cases
        if box.x_start > box.x_end or box.y_start > box.y_end:
            # First case: if the box wraps around on both the x and y axes
            if box.x_start > box.x_end and box.y_start > box.y_end:
                # top left
                draw_grid_square(draw, box.is_coastline, 0, box.x_end, 0, box.y_end)
                # top right
                draw_grid_square(draw, box.is_coastline, box.x_start, image.width, 0, box.y_end)
                # bottom left
                draw_grid_square(draw, box.is_coastline, 0, box.x_end, box.y_start, image.height)
                # bottom right
                draw_grid_square(draw, box.is_coastline, box.x_start, image.width, box.y_start, image.height)
            # Second case: if the box wraps around on the x-axis but not the y-axis
            elif box.x_start > box.x_end:
                # left
                draw_grid_square(draw, box.is_coastline, 0, box.x_end, box.y_start, box.y_end)
                # right
                draw_grid_square(draw, box.is_coastline, box.x_start, image.width, box.y_start, box.y_end)
            else:
            # Third case: if the box wraps around on the y-axis but not the x-axis
                # top
                draw_grid_square(draw, box.is_coastline, box.x_start, box.x_end, 0, box.y_end)
                # bottom
                draw_grid_square(draw, box.is_coastline, box.x_start, box.x_end, box.y_start, image.height)

        else:
        # Fourth case: if the box does not wrap around at all
            draw_grid_square(draw, box.is_coastline, box.x_start, box.x_end, box.y_start, box.y_end)
    # # This line of code is useful for debugging and generating visuals, but we don't want it enabled normally.
    # image.save(f'./ireland-coastline-overlays/ireland_coastline_overlay{box_divisor ** 2}_offset{offset}.png')

    # Another piece of code useful for debugging
    # print(f'Box count {box_count}')
    return boxes, coastline_box_count, box_side_length_pixels

# This function is used to create the image for a specific box in the grid
def crop_image(image, x_min, x_max, y_min, y_max, side_length_px):
    # As in the compute_fractal_dimension() function, we have to consider the 4 possible cases here.
    if x_min > x_max or y_min > y_max:
        cropped_image = Image.new("RGB", (side_length_px, side_length_px), 'white')
        if x_min > x_max and y_min > y_max:
            # Generate the image corresponding to each individual slice
            bottom_right = image.crop((x_min, y_min, image.width, image.height))
            bottom_left = image.crop((0, y_min, x_max, image.height))
            top_right = image.crop((x_min, 0, image.width, y_max))
            top_left = image.crop((0, 0, x_max, y_max))

            # Then paste them all together to create the final box image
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

# Use the processed image generated by ireland_vector_loader.py
image = Image.open('ireland_coastline_processed.png')
# Initialise our dictionary for tracking the side length corresponding coastline count, with the side length as
# the unique key.
side_length_to_coastline_count = {}
# Run 20 trials for each box side length with different grid offsets
grid_offset_samples = 20

# Perform 500 trials (out of both concern for time and fidelity of our image)
for i in range(1, 500):
    # Keep track of our total coastline boxes across each individual trial
    total_coastline_boxes = 0
    average_coastline_boxes = 0
    # If we can use i as a divisor, do so. Otherwise, iterate through the loop.
    if image.width % i == 0:
        # Useful for tracking the current side length value while running, as it the operation can take a while
        print(f"current i value: {i}")
        for j in range(grid_offset_samples):
            # For the first trial, always have no offset. This serves as a useful baseline.
            if j == 0:
                offset = 0
            else:
                # For trials 2-20, generate a valid randome offset. Values greater than (image.width / i) will be redundant
                offset = random.randint(0, int(image.width / i))
            print(f'offset: {offset}')
            boxes, coastline_count, side_length = compute_fractal_dimension(image, i, (255, 255, 255), offset)
            print(f'coastline count: {coastline_count}')
            total_coastline_boxes += coastline_count
        # After computing all our trials for a particular box size, find the mean coastline box count and
        # add a key-value pair to our dictionary.
        average_coastline_boxes = total_coastline_boxes / grid_offset_samples
        side_length_to_coastline_count[side_length] = average_coastline_boxes

# Define our lower and upper fit range. These were found experimentally and can be altered.
fit_lower_px = 2
fit_higher_px = 50
# Filter our dictionary to only include data within the fit range
fit_range = {k:v for k,v in side_length_to_coastline_count.items() if k >= fit_lower_px and k <= fit_higher_px}
numerators = list(fit_range.values())
# The numerators will be the log of our mean coastline count at each side length
numerators = [math.log(i) for i in numerators]

denoms = list(fit_range.keys())
# The denominators will be the inverse of each of our side lengths
denoms = [math.log(1/i) for i in denoms]
# Compute the slope and report it. Plot the trendline along with the individual filtered data points.
slope = np.polyfit(denoms, numerators, 1)
trendline = np.poly1d(slope)
plt.scatter(denoms, numerators)
plt.xlabel(r'$\log(1/\epsilon)$')
plt.ylabel(r'$\log(N_{\epsilon} (S))$')
plt.plot(denoms, trendline(denoms), color='red')
plt.title("Estimating the fractal dimension of Ireland's coastline via box-counting")

print(slope)
plt.show()