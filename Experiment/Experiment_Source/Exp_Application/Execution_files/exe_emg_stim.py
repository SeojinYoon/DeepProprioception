
# Common Libraries
import os
import DeepProprioception_prj_info
import sys

# Custom Libraries
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)
application_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(application_path)

from Type_helper import Exp_type
import sj_file_system
from sj_arduino import connected_ports

# Constants
# # Experiment tye
exp_type = Exp_type.exp_type_outside_mri

# # Camera server
camera_server_host = "192.168.0.20" # "localhost"
camera_server_port = "8003"

# # Arduino
is_use_arduino = "n" # Do not use arduino in emg stim.py because camera_server works with arduino
arduino_port = "-1" # Do not use arduino in emg stim.py because camera_server works with arduino

def run_emg_stim_app(participant_name, is_use_camera_server, is_use_emg):
    print("run_emg_stim_app // ", "participant_name: ", participant_name, "is_use_camera_server: ", is_use_camera_server, "is_use_emg: ", is_use_emg)

    # Execution command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")

    os.system(command)

if __name__ == '__main__':
    """
    Args:
        participant_name: participant name(string)
        is_use_emg: Set y, if you want this application to communicate with EMG system(string)
    """

    # Name
    participant_name = input("Enter the participant name: \n")

    # Camera server
    is_use_camera_server = input("is use camera server? say 'y' or 'n' \n")

    # EMG
    is_use_emg = input("is use emg? say 'y' or 'n' \n")

    # Execution command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")

    os.system(command)
