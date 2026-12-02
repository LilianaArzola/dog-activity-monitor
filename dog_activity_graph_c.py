import matplotlib.pyplot as plt

time_seconds = []
x_values = []
movement_threshold = 0.05
running_threshold = 0.25
activity = []

with open("dog_data.txt", "r") as file:
    next(file)  

    for line in file:
        values = line.strip().split(",")
        time_ms = float(values[0])
        x_g = float(values[1])

        time_seconds.append(time_ms / 1000)
        x_values.append(x_g)

        if len(x_values) == 1:
            activity.append("Resting")
        else:
            change = abs(x_values[-1] - x_values[-2])
            if change > running_threshold:
             activity.append("Running")
            if change > movement_threshold:
                activity.append("Moving")
            else:
                activity.append("Resting")

# Create the graph
plt.plot(time_seconds, x_values)

plt.xlabel("Time (seconds)")
plt.ylabel("X-axis acceleration (g)")
plt.title("Dog Activity During Walk")
plt.grid(True)

# Save the graph as a PDF
plt.savefig("dog_activity_graph.pdf")
plt.show()

print("Graph saved as dog_activity_graph.pdf")
print("\nActivity results:")

for i in range(min(len(time_seconds), len(activity))):
    print(time_seconds[i], "seconds:", activity[i])

print("\nSummary:")
print("Running:", activity.count("Running"))
print("Moving:", activity.count("Moving"))
print("Resting:", activity.count("Resting"))