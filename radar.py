import matplotlib.pyplot as plt
import math
from random import randint

plt.ion()
plt.xlim(0,100)
plt.ylim(0,100)

obstacles = [
]

# for i in range(0, 100):
#     obstacles.append([i,100])
#     obstacles.append([i,0])
#     obstacles.append([100,i])
#     obstacles.append([0,i])

for r in range(100):
    obstacles.append( [ randint(0,100), randint(0,100) ] )

for obstacle in obstacles:
    plt.plot(obstacle[0], obstacle[1], 's', color="red")[0]

def send_wave(start, direction):

    counter = 0

    base = plt.plot(start[0], start[1], '*', color="green")[0]

    if abs(direction[0]) + abs(direction[1]) > 1:

        diagonal = (direction[0]**2 + direction[1]**2)**0.5
        direction[0] /= diagonal
        direction[1] /= diagonal

    position = [start[0] + direction[0], start[1] + direction[1]]

    while True:

        counter += 1

        if counter >= 100:
            base.remove()
            return [-direction[0], -direction[1], 100/2]
        
        if ([round(position[0]), round(position[1])] == start and counter > 1):
            base.remove()
            return [direction[0], direction[1], counter/2]
        
        if ([round(position[0]), round(position[1])] in obstacles):
            # print(counter)
            direction[0] *= -1
            direction[1] *= -1

        position[0] += direction[0]
        position[1] += direction[1]



        if counter % 10 == 0:

            display_x = [position[0]-direction[0], position[0]]
            display_y = [position[1]-direction[1], position[1]]

            plot = plt.plot(display_x,display_y, color="blue")[0]
            plt.pause(0.01)
            plot.remove()
    


# print( send_wave([50,50], [100,100]) )

start = [50,50]

print()
print()

num_waves = 360
for n in range(num_waves):
    angle = ( ( math.pi * 2 ) / num_waves ) * n
    direction = [math.cos(angle), math.sin(angle)]

    detection = send_wave([start[0], start[1]], direction)
    plt.plot(start[0] - round(detection[0] * detection[2]), start[1] - round(detection[1] * detection[2]), 's', color="blue", alpha = 100/num_waves)[0]
    
    print(detection)
    print()

# for detection in detections:
    # if detection[2] < 50:
    

base = plt.plot(start[0], start[1], '*', color="green")[0]

plt.pause(0)


print()