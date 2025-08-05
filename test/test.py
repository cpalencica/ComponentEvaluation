import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.animation as animation


df = pd.read_csv('data.csv')
sorted_df = df.sort_values(by=['x', 'y']).reset_index(drop=True)

original_coordinates = df[['x', 'y']].values.tolist()
sorted_coordinates = sorted_df[['x', 'y']].values.tolist()

# Separate the x and y values for plotting
original_x, original_y = zip(*original_coordinates)
sorted_x, sorted_y = zip(*sorted_coordinates)

# Create the plot
fig, axs = plt.subplots(1, 2, figsize=(12, 6))

# Initialize scatter plots
original_scatter, = axs[0].plot([], [], 'bo', label='Original')
sorted_scatter, = axs[1].plot([], [], 'ro', label='Sorted')

# Set up the axes
for ax in axs:
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.grid(True)
    ax.legend()

axs[0].set_title('Original Coordinates')
axs[1].set_title('Sorted Coordinates')
axs[0].set_xlabel('X')
axs[0].set_ylabel('Y')
axs[1].set_xlabel('X')
axs[1].set_ylabel('Y')

# Animation function
def animate(i):
    # Update data for original scatter plot
    original_scatter.set_data(original_x[:i+1], original_y[:i+1])
    # Update data for sorted scatter plot
    sorted_scatter.set_data(sorted_x[:i+1], sorted_y[:i+1])
    return original_scatter, sorted_scatter

# Create animation
ani = animation.FuncAnimation(fig, animate, frames=len(original_coordinates), interval=500, repeat=False)

# Show the plot
plt.tight_layout()
plt.show()
