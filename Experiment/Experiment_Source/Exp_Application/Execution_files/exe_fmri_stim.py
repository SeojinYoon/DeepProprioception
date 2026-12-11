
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


# # Camera server
is_use_camera_server = "n"
camera_server_host = "None" # do not use in fmri
camera_server_port = "0" # do not use in fmri

# # EMG
is_use_emg = "n" # do not use in fmri

def run_fmri_stim_app(participant_name, is_use_arduino, arduino_port):
    print("run_fmri_stim_app // ", "participant_name: ", participant_name, "is_use_arduino: ", is_use_arduino, "arduino_port: ", arduino_port)

    exp_type = Exp_type.exp_type_mri

    # Execution command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")

    os.system(command)

def run_fmri_fast_stim_app(participant_name, is_use_arduino, arduino_port):
    print("run_fmri_fast_stim_app // ", "participant_name: ", participant_name, "is_use_arduino: ", is_use_arduino, "arduino_port: ", arduino_port)

    exp_type = Exp_type.exp_type_mri_fast

    # Execution command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")

    os.system(command)

if __name__ == '__main__':
    """
    Args:
        name: participant name(string)
        is_use_arduino: Set y, if you want this application to communicate with camera server(string)
        arduino_port: arduino port
    """

    # Name
    participant_name = input("Enter the participant name: \n")

    # Arduino
    is_use_arduino = input("is use arduino? say 'y' or 'n' \n")
    port_info = {}
    if is_use_arduino == "y":
        for i, port in enumerate(connected_ports()):
            print("index: ", str(i) + ", " + "port: ", port)
            port_info[str(i)] = port[0]

    if is_use_arduino == "y":
        arduino_port_index = input("Select arduino port index: ")
        arduino_port = port_info[arduino_port_index]
    else:
        arduino_port = "-1"

    # Execution command
    exp_type = Exp_type.exp_type_mri

    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")

    os.system(command)
