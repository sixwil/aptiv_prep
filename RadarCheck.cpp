
#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <unordered_map>
#include <iomanip>
#include <cstdint>
#include <algorithm>
#include <chrono>


//Decent code written by VSCCOPPILOT using an extra command to add the switch case for engine PIDs.
//This code was a test where multiple ai's were used to generate code and to see which one performed the best.
//First we used a code converter ai from the web which didn't do so well, then we used chatgpt without being logged in which did better but had wierd code that was not simple nor easy to read.
//Then we used the copilot in vsc which did the best job at writing code that worked good enoough for our purpose.
//Every prompt was the same using the old file checkRadar.py to convert to c++ code that would read the same data but do it quicker and more efficient than python.

//The test concluded that since the copilot in vsc had more inputs and more files accessable it could use more context to write a different and more concrete code for our purpose.
//This is however something that is a security risk since the ai has access to more files and data it could use it to train itself on data that shouldn't be leaked.
//Ai's are a tool that speeds up development time but are a safety and security risk if used.

struct CAN {
	uint32_t identifier;
	std::vector<uint8_t> data;
};

static inline std::string trim(const std::string &s) {
	auto a = s.find_first_not_of(" \t\r\n");
	if (a == std::string::npos) return {};
	auto b = s.find_last_not_of(" \t\r\n");
	return s.substr(a, b - a + 1);
}

void parseGeneratedFrames(const std::string &filename, std::vector<CAN> &frames) {
	std::ifstream ifs(filename);
	if (!ifs) {
		std::cerr << "Failed to open file: " << filename << '\n';
		return;
	}

	std::string line;
	while (std::getline(ifs, line)) {
		std::string s = trim(line);
		if (s.empty()) continue;
		std::istringstream iss(s);
		std::string tok;
		if (!(iss >> tok)) continue;
		try {
			uint32_t id = static_cast<uint32_t>(std::stoul(tok, nullptr, 16));
			CAN c{ id, {} };
			while (iss >> tok) {
				unsigned int b = std::stoul(tok, nullptr, 16);
				c.data.push_back(static_cast<uint8_t>(b & 0xff));
			}
			frames.push_back(std::move(c));
		} catch (...) {
			continue;
		}
	}
}

void decode_and_print_radar(const CAN &f) {
	std::vector<uint8_t> d = f.data;
	if (d.size() < 8) d.resize(8, 0);
	std::cout << "Object: " << int(d[0]) << ": "
			  << "Distance: " << int(d[1]) << " m, "
			  << "Speed: " << int(d[2]) << " m/s, "
			  << "Angle: " << int(d[3]) << "°, "
			  << "Confidence: " << int(d[4]) << ", "
			  << "Size: " << int(d[5]) << " width x " << int(d[6]) << " length m "
			  << "Lookup: " << int(d[7]) << '\n';
}

int main(int argc, char **argv) {

	// std::chrono::_V2::steady_clock::time_point start_time = std::chrono::steady_clock::now();
	const std::string framesFile = "frames.log";
	const std::string generatedFile = "generated.log";
	const std::string hexDataFile = "hex_data.txt";

	std::vector<CAN> frames;

	parseGeneratedFrames(hexDataFile, frames);

	std::unordered_map<std::string, double> CarSensors;

	std::unordered_map<std::string, uint8_t> EngineSensors = {
		{"rpm", 0x0c},
		{"speed", 0x0d},
		{"CoolantTemp", 0x05},
		{"ThrottlePos", 0x11},
		{"IntakeAirTemp", 0x0f},
		{"Manifold Absolute Pressure", 0x0B},
		{"Intake Air Temperature", 0x11},
		{"Fuel Pressure Sensor", 0x0A},
		{"Lambda Sensor", 0x14},
		{"Knock Sensor", 0x1f},
		{"Oil Temperature Sensor", 0x5e},
		{"Exhaust Gas Temperature", 0x16},
		{"Oil Pressure Sensor", 0x17},
		{"Boost Pressure Sensor", 0x33}
	};

	for (const auto &f : frames) {
		if (f.data.size() < 3) continue;

		if (f.identifier >= 0x7E8 && f.identifier <= 0x7EF) {
			const auto &data = f.data;
			if (data.size() >= 3 && data[1] == 0x41) { 
				uint8_t pid = data[2];
				switch (pid) {
					case 0x0c: // rpm
						if (data.size() >= 5) {
							double rpm = ((data[3] << 8) | data[4]) / 4.0;
							CarSensors["rpm"] = rpm;
							std::cout << "Engine RPM: " << rpm << "\n";
						}
						break;
					case 0x0d: // speed
						if (data.size() >= 4) {
							double speed = data[3];
							CarSensors["speed"] = speed;
							std::cout << "Speed: " << speed << " km/h\n";
						}
						break;
					case 0x05: // CoolantTemp
						if (data.size() >= 4) {
							double coolant = data[3] - 40;
							CarSensors["coolant"] = coolant;
							std::cout << "Coolant Temp: " << coolant << " °C\n";
						}
						break;
					case 0x11: // ThrottlePos or Intake Air Temperature (Throttle used in original)
						if (data.size() >= 4) {
							double throttle = (data[3] * 100.0) / 255.0;
							CarSensors["throttle"] = throttle;
							std::cout << "throttle: " << throttle << " %\n";
						}
						break;
					case 0x0f: // IntakeAirTemp
						if (data.size() >= 4) {
							double iat = data[3] - 40;
							CarSensors["IntakeAirTemp"] = iat;
							std::cout << "Intake air temp: " << iat << " °C\n";
						}
						break;
					case 0x0B: // Manifold Absolute Pressure
						if (data.size() >= 4) {
							double map_kpa = data[3];
							CarSensors["MAP"] = map_kpa;
							std::cout << "Manifold Absolute Pressure: " << map_kpa << " kPa\n";
						}
						break;
					case 0x0A: // Fuel Pressure Sensor
						if (data.size() >= 4) {
							double fuel_pressure = data[3] * 3.0;
							CarSensors["fuel_pressure"] = fuel_pressure;
							std::cout << "Fuel Pressure: " << fuel_pressure << " kPa\n";
						}
						break;
					case 0x14: // Lambda Sensor
						if (data.size() >= 4) {
							double lambda_val = data[3] / 200.0;
							CarSensors["lambda"] = lambda_val;
							std::cout << "Lambda Sensor: " << lambda_val << "\n";
						}
						break;
					case 0x1f: // Knock Sensor
						if (data.size() >= 4) {
							double knock = data[3];
							CarSensors["knock"] = knock;
							std::cout << "Knock Sensor: " << knock << "\n";
						}
						break;
					case 0x5e: // Oil Temperature Sensor
						if (data.size() >= 4) {
							double oil_temp = data[3] - 40;
							CarSensors["oil_temp"] = oil_temp;
							std::cout << "Oil Temp: " << oil_temp << " °C\n";
						}
						break;
					case 0x16: // Exhaust Gas Temperature
						if (data.size() >= 5) {
							double egt = ((data[3] << 8) | data[4]);
							CarSensors["egt"] = egt;
							std::cout << "Exhaust Gas Temp: " << egt << " °C\n";
						}
						break;
					case 0x17: // Oil Pressure Sensor
						if (data.size() >= 4) {
							double oil_pressure = data[3];
							CarSensors["oil_pressure"] = oil_pressure;
							std::cout << "Oil Pressure: " << oil_pressure << " kPa\n";
						}
						break;
					case 0x33: // Boost Pressure Sensor
						if (data.size() >= 4) {
							double boost = data[3] - 64;
							CarSensors["boost"] = boost;
							std::cout << "Boost Pressure: " << boost << " kPa\n";
						}
						break;
					default:
						break;
				}
			}

		} else if (f.identifier >= 0x500 && f.identifier <= 0x5FF) {
			decode_and_print_radar(f);
		}
	}

	// std::chrono::_V2::steady_clock::time_point stop_time = std::chrono::steady_clock::now();

	// std::string execution_time = std::to_string( std::chrono::duration_cast<std::chrono::microseconds>( (stop_time - start_time)).count());

	// std::cout <<  execution_time << std::endl;

	return 0;
}

