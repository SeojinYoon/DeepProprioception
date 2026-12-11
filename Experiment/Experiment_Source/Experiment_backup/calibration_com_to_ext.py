
# Common Libraries
import DeepProprioception_prj_info
import os
import sys
import shutil
import os

prj_home_path = DeepProprioception_prj_info.prj_home_path
module_path = DeepProprioception_prj_info.module_path

video_recording_path = DeepProprioception_prj_info.video_dir_path

sys.path.append(prj_home_path)
sys.path.append(module_path)

# Custom Libraries
from sj_file_system import str_join
from external_storage_calibration_backup import calibration_backup

# Arguments
date = input("input Date: \n")
calibration_name = input("input calibration name: \n")
external_storage_home_path = input("Input external storage home path \n")

# Constants
comb_participant = str_join([date, calibration_name, "calibration"])
calibration_home = os.path.join(prj_home_path, "Experiment", "Experiment_Data", comb_participant)
external_st_participant_home_path = os.path.join(external_storage_home_path, "DeepProprioception", date +  "_calibration")

if not os.path.exists(external_st_participant_home_path):
    ext_backup_source_path = os.path.join(prj_home_path, "Experiment", "Experiment_Source", "Experiment_backup", "external_storage_calibration_backup.py")
    
    # command = ext_backup_source_path + " -w {directory_path} -d {date}"
    # command = command.format(directory_path = external_storage_home_path,
    #                          date = date)
    # os.system(command)
    # print("exec command: ", command)

    calibration_backup(external_storage_home_path, date)

ext_info_dir_path = os.path.join(external_st_participant_home_path, "experiment_info")
ext_camera_dir_path = os.path.join(external_st_participant_home_path, "Camera")
ext_fc_dir_path = os.path.join(external_st_participant_home_path, "frame_count")

# Experiment info
file_name_arduino_info = str_join([comb_participant, "arduino_info"]) + ".csv"
path = os.path.join(calibration_home, file_name_arduino_info)
shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_arduino_info))

file_name_video_recording_info = str_join([comb_participant, "video_recording_info"]) + ".csv"
path = os.path.join(calibration_home, file_name_video_recording_info)
shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_video_recording_info))

# Frame count
for file_name in os.listdir(calibration_home):
    if "frame_count" in file_name:
        path = os.path.join(calibration_home, file_name)
        shutil.copyfile(path, os.path.join(ext_fc_dir_path, file_name))

# Videos
for file_name in os.listdir(video_recording_path):
    if comb_participant in file_name:
        path = os.path.join(video_recording_path, file_name)
        shutil.copyfile(path, os.path.join(ext_camera_dir_path, file_name))
