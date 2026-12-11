
import os
import DeepProprioception_prj_info
import sys
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)
application_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(application_path)

import sj_file_system

# Constants
# # Camera server
is_use_camera_server = "y"
camera_server_host = "192.168.0.20" # localhost
camera_server_port = "8003"

def run_camera_calibration_app(participant_name):
    print("run_camera_calibration_app // ", "participant_name: ", participant_name)

    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "Camera_calibration.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, camera_server_host, camera_server_port], " ")
    os.system(command)

if __name__ == '__main__':
    """
    Args:
        name: participant name(string)
    """

    # Name
    participant_name = input("Enter the participant name: \n")
    
    # Execution command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "Camera_calibration.py")
    command = sj_file_system.str_join(["python", path, participant_name, is_use_camera_server, camera_server_host, camera_server_port], " ")
    os.system(command)

