from re import match
from scapy.layers.can import CAN
import time

start_time = time.time()

FilesToParse = {"EngineFrames": "frames.log", "RadarFrames": "generated.log", "RadarFrames2": "hex_data.txt"}

frames = []
CarSensors = {}

FirstFile = "frames.log"
GeneratedFile = "generated.log"

def parseGeneratedFrames(FileName):
    with open(FileName) as f:
        for line in f:
            parts = line.strip().split()
            can_id = int(parts[0], 16)
            data = bytes( int(b, 16) for b in parts[1:])
            frames.append(CAN(identifier=can_id, data=data))



# parseGeneratedFrames(FilesToParse["EngineFrames"])
parseGeneratedFrames(FilesToParse["RadarFrames"])
# parseGeneratedFrames(FilesToParse["RadarFrames2"])


for f in frames:
    if f.identifier in range(0x501, 0x50f):
        continue
    f.show()

EngineSensors = {"rpm": 0x0c, "speed": 0x0d, "CoolantTemp": 0x05, "ThrottlePos": 0x11, "IntakeAirTemp": 0x0f, "Manifold Absolute Pressure": 0x0B, "Intake Air Temperature": 0x0f, "Fuel Pressure Sensor": 0x0A, "Lambda Sensor": 0x14, "Knock Sensor": 0x1f, "Oil Temperature Sensor": 0x5e, "Exhaust Gas Temperature": 0x16, "Oil Pressure Sensor": 0x17, "Boost Pressure Sensor": 0x33}

def decode_radar(frame):
    d = frame.data
    if len(d) < 8:
        d = d + bytes(8 -len(d))
    return {
        "object_id": d[0],
        "distance_m": d[1],
        "rel_speed_mps": d[2],
        "angle_deg": d[3],
        "confidence": d[4],
        "width_m": d[5],
        "length_m": d[6],
        "flags": d[7],
    }

for f in frames:
    data = f.data

    if len(data) < 3:
        continue

    if f.identifier in range(0x7E8, 0x7F0):
        pid = data[2]
    
        match pid:
            case 0x0C:
                rpm = ((data[3] << 8) | data[4]) / 4
                CarSensors["rpm"] = rpm
                print(f"Engine RPM: {rpm}")
            case 0x0D:
                speed = data[3]
                CarSensors["speed"] = speed
                print(f"Speed: {speed} km/h")
            case 0x05:
                coolant = data[3] - 40
                CarSensors["coolant"] = coolant
                print(f"Coolant Temp: {coolant} °C")
            case 0x11:
                throttle = (data[3] * 100) /255
                CarSensors["throttle"] = throttle
                print(f"throttle: {throttle} %")
            case 0x0F:
                IntakeAirTemp = data[3] - 40
                CarSensors["IntakeAirTemp"] = IntakeAirTemp
                print(f"Intake air temp: {IntakeAirTemp} °C")
            case 0x0B:
                map_kpa = data[3]
                CarSensors["MAP"] = map_kpa
                print(f"Manifold Absolute Pressure: {map_kpa} kPa")
            case 0x0A:
                fuel_pressure = data[3] * 3  
                CarSensors["fuel_pressure"] = fuel_pressure
                print(f"Fuel Pressure: {fuel_pressure} kPa")
            case 0x14:
                lambda_val = data[3] / 200  
                CarSensors["lambda"] = lambda_val
                print(f"Lambda Sensor: {lambda_val}")
            case 0x1F:
                knock = data[3]
                CarSensors["knock"] = knock
                print(f"Knock Sensor: {knock}")
            case 0x5E:
                oil_temp = data[3] - 40
                CarSensors["oil_temp"] = oil_temp
                print(f"Oil Temp: {oil_temp} °C")
            case 0x16:
                egt = ((data[3] << 8) | data[4])  
                CarSensors["egt"] = egt
                print(f"Exhaust Gas Temp: {egt} °C")
            case 0x17:
                oil_pressure = data[3]  
                CarSensors["oil_pressure"] = oil_pressure
                print(f"Oil Pressure: {oil_pressure} kPa")
            case 0x33:
                boost = data[3] - 64  
                CarSensors["boost"] = boost
                print(f"Boost Pressure: {boost} kPa")


        # Old code before switch case implementation
        # if data[1] == 0x41:   # response to Service 01
        #     pid = data[2]
        #     if pid == EngineSensors["rpm"] and len(data) >= 5:
        #         rpm = ((data[3] << 8) | data[4]) / 4
        #         CarSensors["rpm"] = rpm
        #         print(f"Engine RPM: {rpm}")
        #     if pid == EngineSensors["speed"] and len(data) >= 4:
        #         speed = data[3]
        #         CarSensors["speed"] = speed
        #         print(f"Speed: {speed} km/h")
        #     if pid == EngineSensors["CoolantTemp"] and len(data) >= 4:
        #         coolant = data[3] - 40
        #         CarSensors["coolant"] = coolant
        #         print(f"Coolant Temp: {coolant} °C")
        #     if pid == EngineSensors["ThrottlePos"] and len(data) >= 4:
        #         throttle = (data[3] * 100) /255
        #         CarSensors["throttle"] = throttle
        #         print(f"throttle: {throttle} %")
        #     if pid == EngineSensors["IntakeAirTemp"] and len(data) >= 4:
        #         IntakeAirTemp = data[3] - 40
        #         CarSensors["IntakeAirTemp"] = IntakeAirTemp
        #         print(f"Intake air temp: {IntakeAirTemp} °C")
        #     if pid == EngineSensors["Manifold Absolute Pressure"] and len(data) >= 4:
        #         map_kpa = data[3]
        #         CarSensors["MAP"] = map_kpa
        #         print(f"Manifold Absolute Pressure: {map_kpa} kPa")
        #     if pid == EngineSensors["Fuel Pressure Sensor"] and len(data) >= 4:
        #         fuel_pressure = data[3] * 3  
        #         CarSensors["fuel_pressure"] = fuel_pressure
        #         print(f"Fuel Pressure: {fuel_pressure} kPa")
        #     if pid == EngineSensors["Lambda Sensor"] and len(data) >= 4:
        #         lambda_val = data[3] / 200  
        #         CarSensors["lambda"] = lambda_val
        #         print(f"Lambda Sensor: {lambda_val}")
        #     if pid == EngineSensors["Knock Sensor"] and len(data) >= 4:
        #         knock = data[3]
        #         CarSensors["knock"] = knock
        #         print(f"Knock Sensor: {knock}")
        #     if pid == EngineSensors["Oil Temperature Sensor"] and len(data) >= 4:
        #         oil_temp = data[3] - 40
        #         CarSensors["oil_temp"] = oil_temp
        #         print(f"Oil Temp: {oil_temp} °C")
        #     if pid == EngineSensors["Exhaust Gas Temperature"] and len(data) >= 5:
        #         egt = ((data[3] << 8) | data[4])  
        #         CarSensors["egt"] = egt
        #         print(f"Exhaust Gas Temp: {egt} °C")
        #     if pid == EngineSensors["Oil Pressure Sensor"] and len(data) >= 4:
        #         oil_pressure = data[3]  
        #         CarSensors["oil_pressure"] = oil_pressure
        #         print(f"Oil Pressure: {oil_pressure} kPa")
        #     if pid == EngineSensors["Boost Pressure Sensor"] and len(data) >= 4:
        #         boost = data[3] - 64  
        #         CarSensors["boost"] = boost
        #         print(f"Boost Pressure: {boost} kPa")
                
    elif 0x500 <= f.identifier <= 0x5ff:
        obj = decode_radar(f)
        print(
            f"Object: {obj['object_id']}: "
            f"Distance: {obj['distance_m']} m, "
            f"Speed: {obj['rel_speed_mps']} m/s, "
            f"Angle: {obj['angle_deg']}°, "
            f"Confidence: {obj['confidence']}, "
            f"Size: {obj['width_m']} width x {obj['length_m']} length m "
            f"Lookup: {obj['flags']} "
        )

stop_time = time.time()

execution_time = stop_time - start_time

print(execution_time * 100000)