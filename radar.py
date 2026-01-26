import matplotlib.pyplot as plt
import math
from random import randint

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
for obstacle in obstacles:
    plt.plot(obstacle[0], obstacle[1], 'o', color="red")[0]


#   ~   the idea is that il use classes to run multiple versions of the same wave simultaneously    ~   #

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
        
        #   if wave hits_icons an object, invert its self.direction so it bounces back towards the radar   #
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
                False

            #   return this waves self.direction values, and half the time on the clock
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

    while True:
        
        #   display plot briefly    #
        plt.pause(0.01)

        #   go through the waves    #
        for w in waves:

            #   run the movement procedure  #
            wave_finding = w.movement()

            # #   choose how often the wave movement animation updates / how "smooth" you want it,
            # # (the less often it updates the faster the program can run)   #
            if w.counter % 1 == 0:

                #   display the line    #
                try:
                    w.plot.remove()
                except: False

                w.plot = plt.plot([w.position[0]-w.direction[0], w.position[0]],[w.position[1]-w.direction[1], w.position[1]], color="blue")[0]

            #   if a wave found something remove it from the waves and add its finding to the wave findings array   #
            if wave_finding:
                w.plot.remove()
                wave_findings.append(wave_finding)
                waves.remove(w)
            
        #   if all waves have been deleted return all the waves findings    #
        if waves == []:
            return wave_findings
                


    


#   what position the radar / wave origin has   #
start = [50,50]
#   an array of objects waves have detected #
hits_icons = []
#   an array of when no object was detected by a wave #
misses_icons = []
#   half how long the wave has to not come back for it to be considered to not have detected anything
# (the one way length to the edge of the range)    #
perimeter = 50

# total_detections = []

total_hits = []

# print()
# print()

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



    total_hits.append([])
    for detection in detections:

        # detection.append(angle)
        
        #   if the result came back before the range ran out    #
        if detection[2] < perimeter:

            total_hits[-1].append(detection)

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
            #   add the lack of detection's newly plotted icon to the 'misses_icons' array  #
            misses_icons.append(plt.plot(
                #   same deal here but with the spot the wave went out of range instead of where it found an object     #
                start[0] - round(detection[2] * detection[0]), start[1] - round(detection[2] * detection[1]),
                #   add a light blue X on the edge of the perimeter to signal that no object was detected in this direction     #
                'x', color="cyan")[0])
        
        #   write the detection (or lack thereof) to the console    #
        # print(detection)
        # print()
        

#   add the radar icon to the final plot    #
base = plt.plot(start[0], start[1], '*', color="green")[0]

# total_hits_hex = []

total_hits_hexes = []

print("\n")
for sweep_hits in total_hits:
    print("\n"*2)

    total_hits_hexes.append([])

    for wave_hit in sweep_hits:

        # total_hits_hex[-1].append([wave_hit[0].hex(), wave_hit[1].hex(), wave_hit[2].hex()])
        
        wave_hit_degree = math.degrees( math.atan2( wave_hit[0], wave_hit[1] ) )

        wave_hit_distance_hex = hex( int( wave_hit[2] ) ).split("0x")[-1]
        wave_hit_degree_hex = hex( int( wave_hit_degree ) ).split("0x")[-1]

        wave_hit_distance_hex_string = f"0{wave_hit_distance_hex}"[-2:]
        wave_hit_degree_hex_string = f"0{wave_hit_degree_hex}"[-2:]
        
        total_hits_hexes[-1].append([wave_hit_distance_hex_string, wave_hit_degree_hex_string])

# Byte 0 : Object ID
# Byte 1 : Distance (0.5 m)
# Byte 2 : Rel speed (m/s + 128)
# Byte 3 : Angle (deg + 90)
# Byte 4 : Confidence
# Byte 5 : Width (dm)
# Byte 6 : Length (dm)
# Byte 7 : Flags

id = 0

with open("hex_data.txt","w") as hex_data_text:
    for sweep_hits_hexes in total_hits_hexes:
        print()
        for wave_hits_hexes in sweep_hits_hexes:
            print(wave_hits_hexes[0] + " " + wave_hits_hexes[1])

            id += 1
            object_id = "5" + ( "0" + hex(id).split("0x")[-1] )[-2:]


            hex_data_text.write(
                object_id  + " "
                + wave_hits_hexes[1] * 2 + " "
                + "00" + " "
                + wave_hits_hexes[0] + " "
                # 75%
                + hex(75).split("0x")[-1]
                + "01" + " "
                + "01" + " "
                + "0" + str( randint(0,8) ) + " "
                + "\n"
                )



#   display the final plot indefinitely     #
plt.pause(0)



# print()