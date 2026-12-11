
# Common Libraries
import DeepProprioception_prj_info
import os
import sys
import shutil
import os

prj_home_path = DeepProprioception_prj_info.prj_home_path
module_path = DeepProprioception_prj_info.module_path

video_recording_path = DeepProprioception_prj_info.video_dir_path
document_path = os.path.expanduser('~/Documents')

sys.path.append(prj_home_path)
sys.path.append(module_path)

# Custom Libraries
from sj_file_system import str_join
from Experiment.Experiment_Source.Experiment_backup import external_storage_backup
# Arguments
date = input("input Date: \n")
participant_name = input("input Participant name: \n")
experiment_type = input("input experiment type: mri of emg \n") # mri
external_storage_home_path = input("Input external storage home path \n")

if experiment_type == "emg":
    is_camera_server = input("Does this comuputer use as camera server?: y or n \n")

# Constants
comb_participant = str_join([date, participant_name, experiment_type])
participant_home = os.path.join(prj_home_path, "Experiment", "Experiment_Data", comb_participant)
external_st_participant_home_path = os.path.join(external_storage_home_path, "DeepProprioception", comb_participant)

if not os.path.exists(external_st_participant_home_path):
    """
    ext_backup_source_path = os.path.join(prj_home_path, "Experiment", "Experiment_Source", "Experiment_backup", "external_storage_backup.py")
    
    command = "python " + ext_backup_source_path + " -w {directory_path} -p {participant_name} -d {date} -t {type}"
    command = command.format(directory_path = external_storage_home_path,
                             participant_name = participant_name,
                             date = date,
                             type = experiment_type)
    os.system(command)
    print("exec command: ", command)
    """
    external_storage_backup.backup(working_dir_path = external_storage_home_path, 
                                   participant_name = participant_name, 
                                   today_date = date, 
                                   exp_type = experiment_type)

ext_stimulus_dir_path = os.path.join(external_st_participant_home_path, "stimulus")
ext_response_dir_path = os.path.join(external_st_participant_home_path, "response")
ext_info_dir_path = os.path.join(external_st_participant_home_path, "experiment_info")

if experiment_type == "emg":
    ext_camera_dir_path = os.path.join(external_st_participant_home_path, "Camera")
    ext_emg_dir_path = os.path.join(external_st_participant_home_path, "emg")
    ext_fc_dir_path = os.path.join(external_st_participant_home_path, "frame_count")

    if is_camera_server == "y":
        # Experiment info
        file_name_arduino_info = str_join([comb_participant, "arduino_info"]) + ".csv"
        path = os.path.join(participant_home, file_name_arduino_info)
        shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_arduino_info))

        file_name_video_recording_info = str_join([comb_participant, "video_recording_info"]) + ".csv"
        path = os.path.join(participant_home, file_name_video_recording_info)
        shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_video_recording_info))

        # Frame count
        for file_name in os.listdir(participant_home):
            if "frame_count" in file_name:
                path = os.path.join(participant_home, file_name)
                shutil.copyfile(path, os.path.join(ext_fc_dir_path, file_name))

        # Videos
        for file_name in os.listdir(video_recording_path):
            if comb_participant in file_name:
                path = os.path.join(video_recording_path, file_name)
                shutil.copyfile(path, os.path.join(ext_camera_dir_path, file_name))
    else:
        # Experiment info
        file_name_experiment_info = str_join([comb_participant, "experiment_info"]) + ".csv"
        path = os.path.join(participant_home, file_name_experiment_info)
        shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_experiment_info))

        # Stimulus
        for file_name in os.listdir(participant_home):
            if "stimulus" in file_name:
                path = os.path.join(participant_home, file_name)
                shutil.copyfile(path, os.path.join(ext_stimulus_dir_path, file_name))
        
        # Response
        for file_name in os.listdir(participant_home):
            if "response" in file_name:
                path = os.path.join(participant_home, file_name)
                shutil.copyfile(path, os.path.join(ext_response_dir_path, file_name))

        # emg recording
        #for file_name in os.listdir(document_path):
        #    if comb_participant in file_name:
        #        path = os.path.join(participant_home, file_name)
        #        shutil.copyfile(path, os.path.join(ext_emg_dir_path, file_name))

elif experiment_type == "mri" or experiment_type == "mri_fast":
    # Stimulus
    for file_name in os.listdir(participant_home):
        if "stimulus" in file_name:
            path = os.path.join(participant_home, file_name)
            shutil.copyfile(path, os.path.join(ext_stimulus_dir_path, file_name))

    # Response
    for file_name in os.listdir(participant_home):
        if "response" in file_name:
            path = os.path.join(participant_home, file_name)
            shutil.copyfile(path, os.path.join(ext_response_dir_path, file_name))

    # Experiment_info
    file_name_experiment_info = str_join([comb_participant, "experiment_info"]) + ".csv"
    path = os.path.join(participant_home, file_name_experiment_info)
    shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_experiment_info))

    # Arduino_info
    file_name_arduino_info = str_join([comb_participant, "arduino_info"]) + ".csv"
    path = os.path.join(participant_home, file_name_arduino_info)
    shutil.copyfile(path, os.path.join(ext_info_dir_path, file_name_arduino_info))



        
        
