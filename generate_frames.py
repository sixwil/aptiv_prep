import math
import random

DT = 0.05
DURATION = 5.0
CYCLES = int(DURATION / DT)

frames = []

objects = {
    1: {"distance": 30.0, "rel_speed": -2.0, "angle": 0},   
    2: {"distance": 35.0, "rel_speed": 5.0,  "angle": -10}, 
    3: {"distance": 40.1, "rel_speed": 7.2, "angle": 11}
}

generatedWidth = random.randint(1,20)
generatedLength = random.randint(1,20)


for cycle in range(CYCLES):
    frames.append("500 01 {:02X} 00 00 00 00 00".format(len(objects)))


    for obj_id, o in objects.items():
        o["distance"] += o["rel_speed"] * DT

        dist = min(int(o["distance"]), 255)
        speed = min(max(int(o["rel_speed"]), 0), 255)
        angle = min(max(int(o["angle"]), 0), 255)
        width = min(max(int(generatedWidth), 0), 255)
        length = min(max(int(generatedLength), 0), 255)


        frame = (
            f"50{obj_id} "
            f"{obj_id:02X} "
            f"{dist:02X} "  
            f"{speed:02X} "
            f"{angle:02X} "
            f"60 " 
            f"{width:02X} "
            f"{length:02X} " 
            f"b0 " 
        )

        frames.append(frame)

with open("generated.log", "w") as f:
    f.write("\n".join(frames))
