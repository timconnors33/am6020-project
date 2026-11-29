#  For geopandas, used this as a useful reference for our needs:
#  https://pythongis.org/part2/chapter-06/nb/01-geodataframe.html

import geopandas as gpd
import matplotlib.pyplot as plt
from PIL import Image

# Read the data file sourced from the Tailte Éireann dataset
data = gpd.read_file('d40c1024-82b3-418a-91cd-685c1824aafa.gdb')

# Do some basic exploratory analysis
print(type(data))
print(data.head())
print(data.info())

# Plot the data using gpd's plot function. We can then manipulate the image further using matplotlib.pylot
data.plot(linewidth=1, color='black')

# Turn off the axes so we have a blank image aside from the coastline
plt.axis('off')
plt.savefig('ireland_coastline.png', dpi=600)
# Open the image using PIL and then crop it into a square and save it
image = Image.open('ireland_coastline.png')
difference = image.width - image.height
image = image.crop((difference / 2, 0, image.width - difference / 2, image.height))
image.save('ireland_coastline_processed.png')

# Display the result
plt.show()