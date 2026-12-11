
# Common Library
import os
import sys
from datetime import datetime
import time
from threading import Timer
from screeninfo import get_monitors

# Add custom Library
import DeepProprioception_prj_info
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)

application_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(application_path)

import exp_design, Exp_client
from Type_helper import Exp_type

from sj_file_system import CsvManager, str_join
from sj_arduino import Comm_arduino
import sj_macro
from config import get_exp_participant_name

handwriting_prj = os.path.join(DeepProprioception_prj_info.prj_home_path)
data_dir_path = os.path.join(handwriting_prj, "Experiment", "Experiment_Data")

# Configuration
today_date = datetime.now()
today_date = today_date.strftime("%Y%m%d")

exp_type = Exp_type.change_type(int(sys.argv[3])) # exp_type_test: 0, exp_type_mri: 1, exp_type_outside_mri: 2, exp_type_test: 3, exp_type_mri_fast: 4

origin_participant_name = str_join([today_date, sys.argv[1], Exp_type.name(exp_type)])
log_dir_path = os.path.join(data_dir_path, origin_participant_name)
if not os.path.exists(log_dir_path):
    os.makedirs(log_dir_path)

## to prevent duplicate data
participant_name = get_exp_participant_name(data_dir_path = data_dir_path,
                                            today_date = today_date, 
                                            unique_name = sys.argv[1], 
                                            experiment_type = exp_type,
                                            iteration=0)

if Exp_type.is_mri_exp(exp_type):
    is_full_screen = True # is use full screen?
else:
    is_full_screen = False

monitor_width = get_monitors()[0].width 
monitor_height = get_monitors()[0].height 

is_use_camera_server = True if str(sys.argv[2]) == "y" else False
camera_server_host = sys.argv[4]
camera_server_port = int(sys.argv[5])

is_use_arduino = True if sys.argv[6] == "y" else False
arduino_port = sys.argv[7]

# EMGworks Macro

is_use_emg = True if sys.argv[8] == "y" else False
emg_name, emg_proces_id = None, None
if is_use_emg:
    emg_name, emg_proces_id = sj_macro.find_process("EMG")

    pwa_app = sj_macro.launch_app()
    sj_macro.connect(app = pwa_app, pid = emg_proces_id)
    emg_winow = pwa_app.windows()[0]
    # emg_window_control = sj_macro.access_window_control(app = pwa_app, name = emg_name)

# Print info
print("participant_name: ", participant_name)
print("exp_type: ", Exp_type.name(exp_type))

print("is_full_screen: ", is_full_screen)
print("monitor_width: ", monitor_width)
print("monitor_height: ", monitor_height)

print("is_use_camera_server: ", is_use_camera_server)
print("camera server host: ", camera_server_host)
print("camera server port: ", camera_server_port)

print("is_use_arduino: ", is_use_arduino)
print("Arduino_port: ", arduino_port)

print("EMGworks: ", emg_name, "pid: ", emg_proces_id)

# Arduino
if is_use_arduino:
    arduino = Comm_arduino(port=arduino_port, baudrate=9600)
else:
    arduino = None

# Log
experiment_info_file_format = "{participant_name}_experiment_info"
arduino_info_file_format = "{participant_name}_arduino_info"

# Cache
cache = {}
experiment_csv_manager = CsvManager(dir_path = log_dir_path, file_name = experiment_info_file_format.format(participant_name = origin_participant_name))
experiment_csv_manager.write_header(["event_type", "time"])
cache["experiment_csv_manager"] = experiment_csv_manager

if is_use_arduino:
    arduino_csv_manager = CsvManager(dir_path = log_dir_path, file_name = arduino_info_file_format.format(participant_name = origin_participant_name))
    arduino_csv_manager.write_header(["event_type", "time"])
    cache["arduino_csv_manager"] = arduino_csv_manager

# Camera Communication
if is_use_camera_server:
    Exp_client.connect(host = camera_server_host, port = camera_server_port)
    
def ready_callback(run_iteration):
    if is_use_emg:
        emg_winow.set_focus()
        # emg_window_control.StartButton.click()

    if is_use_camera_server:
        Exp_client.exp_info(participant_name = origin_participant_name,
                            run_index = run_iteration)

def start_run_callback(start_time, iter):
    """
    Callback procedure when a run starts

    :param start_time: start time
    :param iter: run count
    """
    run_number = int(iter) + 1

    print("run start callback")
    
    log_time = datetime.fromtimestamp(start_time)
    log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

    cache["experiment_csv_manager"].write_row(["experiment_start_" + "run" + str(run_number), log_time])

    # Start camera
    if is_use_camera_server:
        Exp_client.video_recording_start(run_number)
    
    # Send start signal
    if is_use_arduino:
        send_exp_start_time = datetime.fromtimestamp(time.time())
        send_exp_start_log_time = send_exp_start_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

        arduino.write_read("s")

        cache["arduino_csv_manager"].write_row(["send_start_signal_" + "run" + str(run_number), send_exp_start_log_time])

        print("emg recording starts", send_exp_start_log_time)

def stop_exp_callback():
    """
    Callback procedure when experiment stops
    """
    if is_use_camera_server:
        Exp_client.end_camera_system()

        time.sleep(0.5)

        Exp_client.disconnect()

def end_run_callback(end_time, iter):
    """
    Callback procedure when a run ends

    :param end_time: start time
    :param iter: run count
    """
    run_number = int(iter) + 1

    print("run end callback")

    log_time = datetime.fromtimestamp(end_time)
    log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

    cache["experiment_csv_manager"].write_row(["experiment_end_" + "run" + str(run_number), log_time])
    
    # Stop camera
    if is_use_camera_server:
        Exp_client.video_recording_stop(run_number)
        
        end_camera = Timer(10, Exp_client.end_camera_system)
        end_camera.start()
    
    # Send stop signal
    if is_use_arduino:
        send_exp_stop_log_time = datetime.fromtimestamp(time.time())
        send_exp_stop_log_time = send_exp_stop_log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")
 
        arduino.write_read("z")

        cache["arduino_csv_manager"].write_row(["send_stop_signal_" + "run" + str(run_number), send_exp_stop_log_time])

        print("emg recording stop", send_exp_stop_log_time)

exp_design.run(participant_name = participant_name,
               exp_type = exp_type,
               data_dir_path = log_dir_path,
               start_run_callback = start_run_callback,
               end_run_callback = end_run_callback,
               ready_callback = ready_callback,
               stop_exp_callback = stop_exp_callback,
               monitor_width = monitor_width,
               monitor_height = monitor_height,
               is_full_screen = is_full_screen)
