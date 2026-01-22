import matplotlib.pyplot as plt
import math
from random import randint

#   make it so the plot (graph space) is update-able    #
plt.ion()

#   set the size of the plot    #
plt.xlim(0,100)
plt.ylim(0,100)


#   create r amount of collision-possible objects at random coordinates     #
obstacles = []
for r in range(100):
    obstacles.append( [ randint(0,100), randint(0,100) ] )
#   display said objects on the plot    #
for obstacle in obstacles:
    plt.plot(obstacle[0], obstacle[1], 'o', color="red")[0]


#   main function   #
def send_wave(start, direction, perimeter):

    #   counts how many "steps" the wave has taken    #
    counter = 0

    #   a lock securing that the direction inversion can not happen multiple times per wave   #
    bounce = False

    #   display where the radar is  #
    base = plt.plot(start[0], start[1], '*', color="green")[0]

    #   if the wave is moving in both axis, make sure its still moving at 1 'distance' per step    #
    if abs(direction[0]) + abs(direction[1]) > 1:

        diagonal = (direction[0]**2 + direction[1]**2)**0.5
        direction[0] /= diagonal
        direction[1] /= diagonal

    #   set up the waves starting position relative to the radar    #
    position = [start[0] + direction[0], start[1] + direction[1]]

    #   send out the wave   #
    while True:

        #   counts how many "steps" the wave has taken    #
        counter += 1
        
        #   if wave hits an object, invert its direction so it bounces back towards the radar   #
        if (
        #   check if the waves position has an object on it     #
        ( [ round(position[0]), round(position[1]) ] in obstacles
        #   to sync up the values, running out the clock also inverts wave direction    #
        or counter >= perimeter*2 )
        #   check that this wave hasn't already inverted,
        # to prevent it from inverting multiple times,
        # making the waves values consistent.  #
        and not bounce
        ):
            #   invert waves direction so it bounces back towards the radar    #
            direction[0] *= -1
            direction[1] *= -1

            #   lock this wave from inverting directions again  #
            bounce = True

        #   return the values from a wave   #
        if (
            #   if the waves position has the radar on it   #
            ([round(position[0]), round(position[1])] == start 
             #  check that the wave is returning (otherwise it would just trigger immediately)   #
             and bounce) 
             #  or if the wave hasn't returned for long enough to have had to go out of range   #
             or counter >= perimeter*2
        ):
            #   remove the icon for this waves base position (the radar its sent from)  #
            base.remove()
            #   return this waves direction values, and half the time on the clock
            # (if the wave hit an object, thats the time required for a one way trip)  #
            return [direction[0], direction[1], counter/2]
        

        #   move the waves position towards its direction   #
        position[0] += direction[0]
        position[1] += direction[1]
        


        #   choose how often the wave movement animation updates / how "smooth" you want it,
        # (the less often it updates the faster the program can run)   #
        if counter % 10 == 0:

            #   create a line from where the wave was to where it is   #
            display_x = [position[0]-direction[0], position[0]]
            display_y = [position[1]-direction[1], position[1]]

            #   display the line    #
            plot = plt.plot(display_x,display_y, color="blue")[0]
            #   display the updated plot briefly    #
            plt.pause(0.01)
            #   remove the line for the next time the plot refreshes    #
            plot.remove()
    


#   what position the radar / wave origin has   #
start = [50,50]
#   an array of objects waves have detected #
hits = []
#   an array of when no object was detected by a wave #
misses = []
#   half how long the wave has to not come back for it to be considered to not have detected anything
# (the one way length to the edge of the range)    #
perimeter = 50

print()
print()

#   how finely you want the circle around the radar to be scanned   #
num_waves = 360
for n in range(num_waves):

    #   find out what part of the circle is this waves direction #
    angle = ( ( math.pi * 2 ) / num_waves ) * n
    direction = [math.cos(angle), math.sin(angle)]

    #   the value returned from sending a wave from 'start' towards 'direction' with a range of 'perimeter'     #
    detection = send_wave([start[0], start[1]], direction, perimeter)
    
    #   if the result came back before the range ran out    #
    if detection[2] < perimeter:
        #   add the detections newly plotted icon to the 'hits' array  #
        hits.append(plt.plot(
            #   gets the objects position by taking the radars position (start's x & y)
            # and subtracting the axis (x's & y's) percent of the distance from it,
            # conveniently also getting the direction by if the values (x & y) are positive or negative  #
            start[0] - round(detection[2] * detection[0]), start[1] - round(detection[2] * detection[1]),
            #   add a dark blue X on the object to signal that it has ben detected  #
            'x', color="blue")[0])

    #   if the range ran out before the wave could come back from an object   #
    else:
        #   add the lack of detection's newly plotted icon to the 'misses' array  #
        misses.append(plt.plot(
            #   same deal here but with the spot the wave went out of range instead of where it found an object     #
            start[0] - round(detection[2] * detection[0]), start[1] - round(detection[2] * detection[1]),
            #   add a light blue X on the edge of the perimeter to signal that no object was detected in this direction     #
            'x', color="cyan")[0])
    
    #   write the detection (or lack thereof) to the console    #
    print(detection)
    print()
    

#   add the radar icon to the final plot    #
base = plt.plot(start[0], start[1], '*', color="green")[0]
#   display the final plot indefinitely     #
plt.pause(0)


print()