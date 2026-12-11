
# Common Library
import os
import sys
import time
from datetime import datetime

# Add custom Library
import DeepProprioception_prj_info
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)
sys.path.append(os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application"))

import Exp_client
from Type_helper import Exp_type
from sj_file_system import str_join

# Paths
handwriting_prj = os.path.join(DeepProprioception_prj_info.prj_home_path)
data_dir_path = os.path.join(handwriting_prj, "Experiment", "Experiment_Data")

# Configuration
today_date = datetime.now()
today_date = today_date.strftime("%Y%m%d")

exp_type = Exp_type.camera_calibration
origin_participant_name = today_date + "_" + sys.argv[1] + "_" + Exp_type.name(exp_type)

def get_exp_participant_name(data_dir_path, today_date, unique_name, experiment_type, iteration = 0):
    """
    Configure participant name prevented duplication

    :param data_dir_path: data directory path(string)
    :param today_date: data(string)
    :param unique_name: unique name for participant(string) ex) DP01
    :param experiment_type: experiment type(Exp_type)
    :param iteration: experiment try count(int), if you fail first experiment, then the iteration increases.
    
    return participant name(string)
    """
    if iteration == 0:
        uq_name_suffix = ""
    else:
        uq_name_suffix = str(iteration)
    
    origin_p_name = str_join([today_date, unique_name, Exp_type.name(experiment_type)])
    local_p_name = str_join([today_date, unique_name, uq_name_suffix, Exp_type.name(experiment_type)])

    data_origin_dir_path = os.path.join(data_dir_path, origin_p_name)

    is_exist = False
    """
    camera_files = list(filter(lambda x: "exp_client" in x, os.listdir(data_origin_dir_path)))

    is_exist = False
    for file_name in camera_files:
        if local_p_name in file_name:
            is_exist = True
            break
    """

    if is_exist:
        print("participant name is duplicated: ", local_p_name)

        return get_exp_participant_name(data_dir_path = data_dir_path,
                                       today_date = today_date,
                                       unique_name = unique_name,
                                       experiment_type = experiment_type,
                                       iteration = iteration + 1)
    else:
        return local_p_name

participant_name = get_exp_participant_name(data_dir_path = data_dir_path, 
                                            today_date = today_date, 
                                            unique_name = sys.argv[1], 
                                            experiment_type = exp_type, 
                                            iteration = 0)

is_use_camera_server = True if str(sys.argv[2]) == "y" else False

camera_server_host = sys.argv[3]
camera_server_port = int(sys.argv[4])

# Print info
print("participant_name: ", participant_name)
print("is_use_camera_server: ", is_use_camera_server)

# Log
log_dir_path = os.path.join(data_dir_path, origin_participant_name)
if not os.path.exists(log_dir_path):
    os.makedirs(log_dir_path)

calibration_run_number = 0

Exp_client.connect(host = camera_server_host, port = camera_server_port)

time.sleep(1)

Exp_client.exp_info(origin_participant_name = origin_participant_name, participant_name = participant_name, run_index = calibration_run_number -1, kill_window=False)

state_messages = [
    "enter s if you want to start recording",
    "enter z if you want to stop recording"
]

state = 0
while True:
    input_key = input(state_messages[state] + "\n")

    if input_key == "s" and state == 0:
        Exp_client.video_recording_start(run_number = calibration_run_number)
        state += 1

    elif input_key == "z" and state == 1:
        Exp_client.video_recording_stop(run_number = calibration_run_number)

        time.sleep(2)

        Exp_client.end_camera_system()

        time.sleep(1)
        
        Exp_client.disconnect()
        
        break
        
