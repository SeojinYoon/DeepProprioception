#!/usr/bin/env python
# coding: utf-8

# # Common Libraries

# Communication Libraries\\
import imp
import flask
from flask import Flask, render_template
from flask_socketio import SocketIO, send, emit
from ftplib import FTP
from netifaces import interfaces, ifaddresses, AF_INET

# Logging
import logging
import time
from datetime import datetime

# Others
import os
import json

# # Custom Libraries

import DeepProprioception_prj_info

import sys
sys.path.append(DeepProprioception_prj_info.module_path)
from sj_file_system import CsvManager

from sj_arduino import connected_ports, Comm_arduino, find_arduino_automatically

# Video recording
recording_module_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(recording_module_path)

import Camera_module

# # Configuration

# is_use_camera = True # True
# is_use_arduino = True
# server_port = 8003 # port

is_use_camera = True if str(sys.argv[1]) == "y" else False
is_use_arduino = True if str(sys.argv[2]) == "y" else False
server_port = int(sys.argv[3])
arduino_port = sys.argv[4]
required_camera_indexes = [int(i) for i in sys.argv[5].split(",")]

# # Print

print("is_use_camera: ", "Yes" if is_use_camera else "No")
print("is_use_arduino: ", "Yes" if is_use_arduino else "No")
print("Camera server Port: ", str(server_port))
print("Arduino_port: ", arduino_port)
print("required_camera_indexes: ", required_camera_indexes)

print()
for ifaceName in interfaces():
    addresses = [i['addr'] for i in ifaddresses(ifaceName).setdefault(AF_INET, [{'addr':'No IP addr'}] )]
    addresses = list(filter(lambda x: x != "No IP addr", addresses))
    
    if len(addresses) != 0:
        print("Camera server interface: " + ifaceName + ", " + "IP: " + ' '.join(addresses))

arduino_info_file_format = "{participant_name}_arduino_info"

global arduino_info
arduino_info = {}

# # Constants

# initialize the server
app = Flask(__name__)
app.logger.setLevel(logging.DEBUG)
app.config['SECRET_KEY'] = 'secret!'

socketio = SocketIO(app, logger=True)


# # Function

def logging_message(route = "", message = ""):
    # time
    log_time = datetime.fromtimestamp(time.time())
    log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")
    
    # IP
    client_ip = flask.request.environ.get("HTTP_X_REAL_IP", flask.request.remote_addr)
    
    # log
    app.logger.info("(%s) (%s) (%s), %s", log_time, client_ip, route, message)
    print(log_time, client_ip, route, message)


# # Events

cache = {
    "participant_name": None,
    "run_index" : None
}


# # Contants

@app.route("/")
def root():
    return "CLMNLab"

@socketio.event
def message(data):
    print('I received a message:')
    print(data)
    
@socketio.event
def connect():
    print("I'm connected!")
    
@socketio.event
def connect_error(error):
    print("The connection failed!")
    
@socketio.event
def disconnect():
    print("I'm disconnected!")


# # Connection handlers

@socketio.on('connect')
def handle_connect():
    print("connect")
    
    return "connected"

@socketio.on('disconnect')
def handle_disconnect():
    print("disconnect")
    
    return "disconnected"

@socketio.on("exp_info")
def on_exp_info(json):
    cache["origin_participant_name"] = json["origin_participant_name"]
    cache["participant_name"] = json["participant_name"]
    cache["run_index"] = json["run_index"]

    print(json)
    cache["kill_window"] = bool(json["kill_window"])

    # Log    
    log_dir_path = os.path.join(DeepProprioception_prj_info.prj_home_path, 
                                "Experiment", "Experiment_Data",
                                cache["origin_participant_name"])
    if not os.path.exists(log_dir_path):
        os.mkdir(log_dir_path)
        
    log_file_name = cache["participant_name"] + "_camera_server" + ".log"
    log_file_path = os.path.join(log_dir_path, log_file_name)
    logging.basicConfig(filename=log_file_path, level=logging.DEBUG)
    
    logging_message(route = "exp_info", message = cache["participant_name"])
    
    arduino_csv_manager = CsvManager(dir_path = log_dir_path, file_name = arduino_info_file_format.format(participant_name = cache["origin_participant_name"]))
    arduino_csv_manager.write_header(["event_type", "time"])

    cache["arduino_csv_manager"] = arduino_csv_manager
    
    # Camera Ready
    Camera_module.ready(required_camera_indexes = required_camera_indexes, 
                        run_index = cache["run_index"], 
                        origin_participant_name = cache["origin_participant_name"],
                        participant_name = cache["participant_name"], 
                        kill_window = cache["kill_window"])

    # Arduino
    if is_use_arduino:
        arduino_info["arduino"] = Comm_arduino(port=arduino_port, baudrate=9600)  # /dev/cu.usbmodem14201, COM3
    else:
        arduino = None

    print("arduino server port: ", arduino_port)

    return "received exp info"

@socketio.on("video_recording_start")
def on_recording_start(json):
    run_number = json["run_number"]
    
    print("video_recording_start", "run" + str(run_number))
    if is_use_camera:
        Camera_module.start_record()
        logging_message(route = "video_recording_start", message = "")
    
    time.sleep(1)

    if is_use_arduino:
        send_arduino_start_time = datetime.fromtimestamp(time.time())
        send_arduino_start_time = send_arduino_start_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

        arduino_info["arduino"].write_read("s") # send start signal
        cache["arduino_csv_manager"].write_row(["send_start_signal_" + "run" + run_number, send_arduino_start_time])

    return "received video_recording_start"

@socketio.on("video_recording_stop")
def on_recording_stop(json):
    run_number = json["run_number"]

    print("video_recording_stop" + "run" + str(run_number))
    if is_use_arduino:
        send_arduino_stop_time = datetime.fromtimestamp(time.time())
        send_arduino_stop_time = send_arduino_stop_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

        arduino_info["arduino"].write_read("z") # send stop signal
        cache["arduino_csv_manager"].write_row(["send_stop_signal_" + "run" + run_number, send_arduino_stop_time])

    time.sleep(1)

    if is_use_camera:
        Camera_module.stop_record()
        logging_message(route = "video_recording_stop", message = "")
    
    return "received video_recording_stop"

@socketio.on("end_camera_system")
def on_end_camera_system():
    Camera_module.end_camera_system()
    logging_message(route = "end_camera_system", message = "")

    return "received end_camera_system"

if __name__ == '__main__':
    socketio.run(app, host = "0.0.0.0", port = server_port)

