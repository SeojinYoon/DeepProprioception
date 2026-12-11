#!/usr/bin/env python
# coding: utf-8

# # Common Libraries

# In[14]:


"""
Communication Libraries
"""
import socketio
from socketIO_client import SocketIO, LoggingNamespace

"""
Common libraries
"""
import os
import json
from datetime import datetime
import time
import sys
import logging


# # Custom Libraries

import DeepProprioception_prj_info


# # Local constans and variables

cache = {
    "participant_name": None,
    "run_index" : None
}

def is_unknown(info, key):
    try:
        if info[key] == None:
            return True
        else:
            return False
    except:
        return True

def logging_message(route = "", message = ""):
    log_time = datetime.fromtimestamp(time.time())
    log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")
    
    message_format = "({log_time}), ({route}), ({participant_name}), (r{run}), {message}"
    
    participant_name = "Unknown" if is_unknown(cache, "participant_name") else cache["participant_name"]
    run_index = -100 if is_unknown(cache, "run_index") else cache["run_index"]
    message = message_format.format(log_time = log_time, 
                                    route = route,
                                    participant_name = participant_name,
                                    run = str(run_index + 1),
                                    message = message)
    
    logging.debug(message)


sio = socketio.Client()

@sio.event
def message(data):
    print('I received a message:')
    print(data)
    
@sio.event
def connect():
    print("I'm connected!")
    
@sio.event
def connect_error(error):
    print("The connection failed!")
    
@sio.event
def disconnect():
    print("I'm disconnected!")


# # Convenient Functions


def connect(host, port):
    sio.connect("http://"+ host + ":" + str(port))
    print("try connect")

def disconnect():
    sio.disconnect()
    print("try disconnect")

def exp_info(origin_participant_name, participant_name, run_index, kill_window = True):
    cache["origin_participant_name"] = origin_participant_name
    cache["participant_name"] = participant_name
    cache["run_index"] = run_index
    cache["kill_window"] = kill_window
    
    # Log path
    log_dir_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Data", origin_participant_name)
    log_file_name = "{participant_name}_exp_client.log"
    log_file_path = os.path.join(log_dir_path, log_file_name).format(participant_name = participant_name)
    logging.basicConfig(filename=log_file_path, level=logging.DEBUG)
    
    sio.emit("exp_info", {
        "origin_participant_name" : cache["origin_participant_name"],
        "participant_name" : cache["participant_name"],
        "run_index" : cache["run_index"],
        "kill_window" : kill_window
    })
    logging_message(route = "exp_info", message = "exp_info")
    
def exp_info_calibration(participant_name):
    cache["participant_name"] = participant_name

def video_recording_start(run_number):
    sio.emit('video_recording_start', {
        "run_number" : str(run_number)
    })
    logging_message(route = "video_recording_start", message = "")
    
def video_recording_stop(run_number):
    sio.emit('video_recording_stop', {
        "run_number" : str(run_number)
    })
    logging_message(route = "video_recording_stop", message = "")

def end_camera_system():
    sio.emit('end_camera_system')
    logging_message(route = "end_camera_system", message = "")
    
