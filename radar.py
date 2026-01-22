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


#   ~   the idea is that il use classes to run multiple versions of the same wave simultaneously    ~   #

class wave:
    def __init__(self, start, direction, perimeter):

        self.start = start
        self.direction = direction
        self.perimeter = perimeter

        #   counts how many "steps" the wave has taken    #
        self.counter = 0

        #   a lock securing that the direction inversion can not happen multiple times per wave   #
        self.bounce = False

        #   display where the radar is  #
        self.base = plt.plot(self.start[0], self.start[1], '*', color="green")[0]

        #   if the wave is moving in both axis, make sure its still moving at 1 'distance' per step    #
        if abs(self.direction[0]) + abs(self.direction[1]) > 1:

            diagonal = (self.direction[0]**2 + self.direction[1]**2)**0.5
            self.direction[0] /= diagonal
            self.direction[1] /= diagonal

        #   set up the waves starting position relative to the radar    #
        self.position = [self.start[0] + self.direction[0], self.start[1] + self.direction[1]]

    def movement(self):
        #   counts how many "steps" the wave has taken    #
        self.counter += 1
        
        #   if wave hits an object, invert its self.direction so it bounces back towards the radar   #
        if (
        #   check if the waves position has an object on it     #
        ( [ round(self.position[0]), round(self.position[1]) ] in obstacles
        #   to sync up the values, running out the clock also inverts wave self.direction    #
        or self.counter >= self.perimeter*2 )
        #   check that this wave hasn't already inverted,
        # to prevent it from inverting multiple times,
        # making the waves values consistent.  #
        and not self.bounce
        ):
            #   invert waves self.direction so it bounces back towards the radar    #
            self.direction[0] *= -1
            self.direction[1] *= -1

            #   lock this wave from inverting directions again  #
            self.bounce = True

        #   return the values from a wave   #
        if (
            #   if the waves position has the radar on it   #
            ([round(self.position[0]), round(self.position[1])] == self.start 
             #  check that the wave is returning (otherwise it would just trigger immediately)   #
             and self.bounce) 
             #  or if the wave hasn't returned for long enough to have had to go out of range   #
             or self.counter >= self.perimeter*2
        ):
            #   remove the icon for this waves base position (the radar its sent from)  #
            try:
                self.base.remove()
            except:
                a = "a"
            #   return this waves self.direction values, and half the time on the clock
            # (if the wave hit an object, thats the time required for a one way trip)  #
            return [self.direction[0], self.direction[1], self.counter/2]
        

        #   move the waves position towards its self.direction   #
        self.position[0] += self.direction[0]
        self.position[1] += self.direction[1]
        


        # #   choose how often the wave movement animation updates / how "smooth" you want it,
        # # (the less often it updates the faster the program can run)   #
        # if self.counter % 1 == 0:

        #     #   create a line from where the wave was to where it is   #
        #     display_x = [self.position[0]-self.direction[0], self.position[0]]
        #     display_y = [self.position[1]-self.direction[1], self.position[1]]

        #     #   display the line    #
        #     self.plot = plt.plot(display_x,display_y, color="blue")[0]
        #     #   display the updated plot briefly    #
        #     plt.pause(0.01)
        #     #   remove the line for the next time the plot refreshes    #
        #     self.plot.remove()

#   main function   #
def send_waves(start, direction, perimeter):


    #   send out the wave   #
    # w1 = wave(start, [direction[0], direction[1]], perimeter)
    # w2 = wave(start, [direction[0], direction[1]+.1], perimeter)
    # w3 = wave(start, [direction[0], direction[1]+.2], perimeter)

    # w2 = wave(start, [-direction[0], -direction[1]], perimeter)
    # w3 = wave(start, [direction[1], -direction[0]], perimeter)
    # w4 = wave(start, [-direction[1], direction[0]], perimeter)


    # wn = [w1,w2,w3]
    # wn = [w1,w2,w3,w4]
    wn = []
    for i in range(-50, +50):
        

        spread = [
            direction[0] * math.cos(i / 100) - direction[1] * math.sin(i / 100),
            direction[0] * math.sin(i / 100) + direction[1] * math.cos(i / 100)
        ]

        # if direction[0] > direction[1]:
        #     spread[1] += (i/10)

        # if direction[0] < direction[1]:
        #     spread[0] += (i/10)


        wn.append( wave(start, spread, perimeter) )


    wmn = []

    while True:
     
        plt.pause(0.01)

        for w in wn:
            wm = w.movement()

            if w.counter % 1 == 0:

                #   display the line    #
                try:
                    w.plot.remove()
                except: a = "a"
                w.plot = plt.plot([w.position[0]-w.direction[0], w.position[0]],[w.position[1]-w.direction[1], w.position[1]], color="blue")[0]
                # w2.plot = plt.plot(display_x,display_y, color="blue")[0]
                #   display the updated plot briefly    #
                # plt.pause(0.01)
                #   remove the line for the next time the plot refreshes    #
                # w.plot.remove()

            if wm:
                w.plot.remove()
                wmn.append(wm)
                wn.remove(w)
            
        
        if wn == []:
            return wmn
                


    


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
num_waves = 10
for n in range(num_waves):

    #   find out what part of the circle is this waves direction #
    angle = ( ( math.pi * 2 ) / num_waves ) * n
    direction = [math.cos(angle), math.sin(angle)]

    #   the value returned from sending a wave from 'start' towards 'direction' with a range of 'perimeter'     #
    detections = send_waves([start[0], start[1]], direction, perimeter)

    for detection in detections:
        
        #   if the result came back before the range ran out    #
        if detection[2] < perimeter:
            #   add the detection newly plotted icon to the 'hits' array  #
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