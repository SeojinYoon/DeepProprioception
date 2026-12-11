
# Common Libraries
import os
import DeepProprioception_prj_info
import sys

# Custom Libraries
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)
application_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(application_path)

import sj_file_system
from Type_helper import Exp_type
from sj_arduino import connected_ports

# Constants

# # Camera server
camera_server_host = "192.168.0.20" # localhost
camera_server_port = "8003"

def run_test_stim_app(participant_name, is_use_camera_server, is_use_arduino, arduino_port, is_use_emg, is_use_watcom):
    print("run_test_stim_app // ", "participant_name: ", participant_name, "is_use_camera_server: ", is_use_camera_server, "is_use_arduino: ", is_use_arduino, "arduino_port: ", arduino_port, "is_use_emg: ", is_use_emg)

    print("is_use_watcom: ", is_use_watcom)
    if is_use_watcom == "y":
        exp_type = Exp_type.exp_type_watcom_test

        # Execution command
        path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_watcom.py")
        command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")
        os.system(command)

    else:
        exp_type = Exp_type.exp_type_test

        # Execution command
        path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
        command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")
        os.system(command)

if __name__ == '__main__':
    """
    Args:
        name: participant name(string)
        is_use_camera_server: Set y, if you want this application to communicate with camera server(string)
        is_use_arduino: Set y, if you want this application to communicate with camera server(string)
        arduino_port: arduino port(string)
        is_use_emg: Set y, if you want this application to communicate with EMG system(string)
    """

    # Name
    participant_name = input("Enter the participant name: \n")

    # Camera server
    is_use_camera_server = input("is use camera server? say 'y' or 'n' \n")
    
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

    # EMG
    is_use_emg = input("is use emg? say 'y' or 'n' \n")

    # Watcome
    is_use_watcom = input("is use watcom? say 'y' or 'n' \n")

    if is_use_watcom == "y":
        exp_type = Exp_type.exp_type_watcom_test
    else:
        exp_type = Exp_type.exp_type_test

    # Execution command
    if is_use_watcom == "y":
        path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_watcom.py")
        command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")
    else:
        path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "design_only.py")
        command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, str(exp_type), camera_server_host, camera_server_port, is_use_arduino, arduino_port, is_use_emg], " ")

    os.system(command)
