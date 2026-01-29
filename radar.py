import matplotlib.pyplot as plt
import math
from random import randint

#   "omnipresent" super-variable(s)   #
visualize = False

if visualize:
    #   make it so the plot (graph space) is update-able    #
    plt.ion()

    plt.figure(figsize=(5,5))

    #   set the size of the plot    #
    plt.xlim(0,100)
    plt.ylim(0,100)


#   create r amount of collision-possible objects at random coordinates     #
obstacles = []
for r in range(100):
    obstacles.append( [ randint(0,100), randint(0,100) ] )
#   display said objects on the plot    #
if visualize:
    for obstacle in obstacles:
        plt.plot(obstacle[0], obstacle[1], 'o', color="red")[0]


#   a class for each unique wave    #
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
        if visualize:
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
        
        #   if wave hits an object, invert its direction so it bounces back towards the radar   #
        if (
        #   check if the waves position has an object on it     #
        ( [ round(self.position[0]), round(self.position[1]) ] in obstacles
        #   to sync up the values, running out the clock also inverts wave direction    #
        or self.counter >= self.perimeter*2 )
        #   check that this wave hasn't already inverted,
        # to prevent it from inverting multiple times,
        # making the waves values consistent.  #
        and not self.bounce
        ):
            #   invert waves direction so it bounces back towards the radar    #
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
                False

            #   return this waves direction values, and half the time on the clock
            # (if the wave hit an object, thats the time required for a one way trip)  #
            print([self.direction[0], self.direction[1], self.counter/2])
            return [self.direction[0], self.direction[1], self.counter/2]
        

        #   move the waves position towards its self.direction   #
        self.position[0] += self.direction[0]
        self.position[1] += self.direction[1]
        



   

#   main function   #
def send_waves(start, direction, perimeter):


    #   a wave is one of the lines sent out   #
    waves = []

    #   send out a 100 lines    #
    for i in range(-50, +50):
        

        #   using math to rotate the waves by what i value it has   #
        spread = [
            direction[0] * math.cos(i / 100) - direction[1] * math.sin(i / 100),
            direction[0] * math.sin(i / 100) + direction[1] * math.cos(i / 100)
        ]

        #   add the wave    #
        waves.append( wave(start, spread, perimeter) )


    #   if a wave has a return value    #
    wave_findings = []

    print("\n"*2)

    #   until all waves have returned or timed out  #
    while True:
        
        #   display plot briefly    #
        if visualize:
            plt.pause(0.01)

        #   go through the waves    #
        for w in waves:

            #   run the movement procedure  #
            wave_finding = w.movement()

            # #   choose how often the wave movement animation updates / how "smooth" you want it,
            # # (the less often it updates the faster the program can run)   #
            #   (doesn't work as well now with multiple waves running at the same time)  #
            if w.counter % 1 == 0 and visualize:

                #   display the line    #
                try:
                    w.plot.remove()
                except: False

                w.plot = plt.plot([w.position[0]-w.direction[0], w.position[0]],[w.position[1]-w.direction[1], w.position[1]], color="blue")[0]

            #   if a wave found something remove it from the waves and add its finding to the wave findings array   #
            if wave_finding:
                if visualize:
                    w.plot.remove()
                wave_findings.append(wave_finding)
                waves.remove(w)
            
        #   if all waves have been deleted return all the waves findings    #
        if waves == []:
            return wave_findings
                


    

#   what position the radar / wave origin has   #
start = [50,50]
#   an array of objects waves have detected     #
hits_icons = []
#   an array of when no object was detected by a wave #
misses_icons = []
#   half how long the wave has to not come back for it to be considered to not have detected anything
# (the one way length to the edge of the range)    #
perimeter = 50

#   an array of all the waves returning with objects    #
total_hits = []

#   how finely you want the circle around the radar to be scanned   #
num_waves = 10
for n in range(num_waves):

    #   find out what part of the circle is this waves direction #
    angle = ( ( math.pi * 2 ) / num_waves ) * n
    direction = [math.cos(angle), math.sin(angle)]

    #   the value returned from sending a wave from 'start' towards 'direction' with a range of 'perimeter'     #
    detections = send_waves([start[0], start[1]], direction, perimeter)



    #   optimization so that the same spot is'nt marked quite as many times     #

    detections_unique = []
    detections_round = []

    for detection in detections:
        detection_round = [ round(detection[0]*10)/10, round(detection[1]*10)/10, detection[2] ]

        if detection_round not in detections_round:
            detections_round.append(detection_round)
            detections_unique.append(detection)
    
    detections = detections_unique


    #   make the waves be sorted into what sweep they were a part of    #
    total_hits.append([])

    for detection in detections:

        
        #   if the result came back before the range ran out    #
        if detection[2] < perimeter:

            #   add the hits to the latest sweep sub-array  #
            total_hits[-1].append(detection)

            if visualize:
                #   add the detection newly plotted icon to the 'hits_icons' array  #
                hits_icons.append(plt.plot(
                    #   gets the objects position by taking the radars position (start's x & y)
                    # and subtracting the axis (x's & y's) percent of the distance from it,
                    # conveniently also getting the direction by if the values (x & y) are positive or negative  #
                    start[0] - round(detection[2] * detection[0]), start[1] - round(detection[2] * detection[1]),
                    #   add a dark blue X on the object to signal that it has ben detected  #
                    'x', color="blue", alpha=1)[0])

        #   if the range ran out before the wave could come back from an object   #
        else:
            if visualize:
                #   add the lack of detection's newly plotted icon to the 'misses_icons' array  #
                misses_icons.append(plt.plot(
                    #   same deal here but with the spot the wave went out of range instead of where it found an object     #
                    start[0] - round(detection[2] * detection[0]), start[1] - round(detection[2] * detection[1]),
                    #   add a light blue X on the edge of the perimeter to signal that no object was detected in this direction     #
                    'x', color="cyan")[0])
        
        #   write the detection (or lack thereof) to the console    #
        # print(detection)
        # print()
        

if visualize:
    #   add the radar icon to the final plot    #
    base = plt.plot(start[0], start[1], '*', color="green")[0]


#           the part where the values are turned to hex and later written down in a txt file            #

total_hits_hexes = []

# print("\n")

#   for each "round" of waves   #
for sweep_hits in total_hits:
    # print("\n"*2)

    #   sort the hexes by sweeps too    #
    total_hits_hexes.append([])

    #   for each "line" in the sweep    #
    for wave_hit in sweep_hits:

        #   send the one degree value instead of the x & y directions   #
        wave_hit_degree = math.degrees( math.atan2( wave_hit[0], wave_hit[1] ) )

        #   turn the values into hex and remove the "0x" prefix     #
        wave_hit_distance_hex = hex( int( wave_hit[2] ) ).split("0x")[-1]
        wave_hit_degree_hex = hex( int( wave_hit_degree ) ).split("0x")[-1]

        #   make it so if the hex value is only one digit ad a "0" in front (but not if its already 2 digits)   #
        wave_hit_distance_hex_string = f"0{wave_hit_distance_hex}"[-2:]
        wave_hit_degree_hex_string = f"0{wave_hit_degree_hex}"[-2:]
        
        #   add all the hex-ed values to the latest sweep of the array  #
        total_hits_hexes[-1].append([wave_hit_distance_hex_string, wave_hit_degree_hex_string])


#   id notates what object is being tracked     #
id = 0

#   hardcoded value for how sure you are of the data, (not really implemented)      #
confidence = hex(75).split("0x")[-1]

#   create and/or write to the hex_data.txt text file   #
with open("hex_data.txt","w") as hex_data_text:
    #   for each group of waves in all waves    #
    for sweep_hits_hexes in total_hits_hexes:

        #   apparently flags are a random value based on what sweep you're in, idk man ask Johan S, -Sixten W   #
        flags = "0" + str(randint(0,8))

        #   for each individual wave in sweep   #
        for wave_hits_hexes in sweep_hits_hexes:

            #   id works as an enumerator keeping track of the object being tracked     #
            id += 1

            #   hex id and hex "500" id     #
            general_id = ( "0" + hex(id).split("0x")[-1] )[-2:]
            object_id = "5" + general_id
            
            #   the row of values being written to the text file    #
            hex_values = ( f"{object_id} {general_id} "    # the hex id and the "500" hex id   #
            + f"{wave_hits_hexes[1]} "   #   half the time it took for the wave used to determine the one way distance   #
            + "00 "  #   differences in speed for the radar and the object, both are stationary at this moment   #
            + f"{wave_hits_hexes[0]} "   #   the angle from the radar the wave was send at   #
            + f"{confidence} "   #   how sure you are of the data, (hardcoded and not really used)   #
            + "01 01 "   #   the width and height of the object, object are still points so they are so far always 1x1
            + f"{flags} "    #   flags   (value randomized from 0-7 every sweep, )
            + "\n" )  #   end of row      #

            #   actually write the hex values to the text file  #
            hex_data_text.write(hex_values)


if visualize:
#   display the final plot indefinitely     #
    plt.pause(0)
