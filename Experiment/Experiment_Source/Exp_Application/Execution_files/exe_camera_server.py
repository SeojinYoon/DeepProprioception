
import os
import platform
import DeepProprioception_prj_info
import sys
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)

import sj_file_system
from sj_arduino import connected_ports

# Camera
is_use_camera="y"
camera_server_port="8003"

def run_camera_server(is_use_arduino, arduino_port, camera_indexes):
    print("run_camera_server // ", "is_use_arduino: ", is_use_arduino, "arduino_port: ", arduino_port, "camera_indexes: ", camera_indexes)

    required_camera_indexes = sj_file_system.str_join(camera_indexes, ",")

    # Command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "Camera_server.py")
    command = sj_file_system.str_join(["python", path, is_use_camera, is_use_arduino, camera_server_port, arduino_port, required_camera_indexes], " ")

    os.system(command)

def check_camera_connection():
    # Check connected cameras
    try:
        if platform.platform().startswith("mac"):
            os.system("ffmpeg -f avfoundation -list_devices true -i ''")
        elif platform.platform().startswith("Windows"):
            os.system("ffmpeg -list_devices true -f dshow -i dummy")
    except:
        pass

if __name__ == '__main__':
    """
    Args:
        is_use_arduino: Set y, if you want this application to communicate with camera server(string)
        arduino_port: arduino port(string)
        camera_indexes: camera's indexes(list)
    """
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
        
    check_camera_connection()

    required_camera_indexes = []

    n_select_camera = 2
    for i in range(n_select_camera):
        print("\n")
        camera_index = input("select camera{camera_n}'s camera_index: ".format(camera_n = str(i+1)))
        required_camera_indexes.append(camera_index)

    required_camera_indexes = sj_file_system.str_join(required_camera_indexes, ",")

    # Command
    path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "Camera_server.py")
    command = sj_file_system.str_join(["python", path, is_use_camera, is_use_arduino, camera_server_port, arduino_port, required_camera_indexes], " ")

    os.system(command)
