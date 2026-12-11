#!/usr/bin/env python
# coding: utf-8

import os
import sys
import DeepProprioception_prj_info

prj_home_path = DeepProprioception_prj_info.prj_home_path

# Storage
server_storage_path = "/mnt/sdb2/DeepDraw"
external_storage_path = "/mnt/tmp/DeepProprioception"

# Participant name
date = str(input("input Date: \n"))
participant_name = str(input("input Participant name: \n"))
exp_type = str(input("input experiment type: mri of emg \n")) # mri

print(f'experiment_type: {exp_type}')
if exp_type == "mri" or exp_type == "mri_fast":
    mri_participant_name = str(input("input mri participant name: \n")) # mri
    comb_mri_participant_name = date + "_" + mri_participant_name
    
comb_participant_name = date + "_" + participant_name + "_" + exp_type
calibration_name = date + "_" + "calibration"

# Data path
project_path = os.path.join(server_storage_path, "Projects")
server_data_path = os.path.join(project_path, comb_participant_name)
ex_st_data_path = os.path.join(external_storage_path, comb_participant_name)

# Make directory
os.mkdir(server_data_path)
if exp_type == "mri" or exp_type == "mri_fast":
    os.mkdir(os.path.join(server_data_path, "Biopack"))

os.mkdir(os.path.join(server_data_path, "Camera1"))
os.mkdir(os.path.join(server_data_path, "Camera2"))
os.mkdir(os.path.join(server_data_path, "Tablet"))
os.mkdir(os.path.join(server_data_path, "Stimulus"))

opensim_dir_path = os.path.join(server_data_path, "Opensim")
os.mkdir(opensim_dir_path)
os.mkdir(os.path.join(opensim_dir_path, "TRC_files"))
os.mkdir(os.path.join(opensim_dir_path, "IK_files"))
os.mkdir(os.path.join(opensim_dir_path, "ID_files"))

so_result_dir_path = os.path.join(opensim_dir_path, "SO_results")
os.mkdir(so_result_dir_path)
os.mkdir(os.path.join(so_result_dir_path, "SO_plots"))

# Server data path

# # stimulus data path
server_stimulus_dir_path = os.path.join(server_data_path, "Stimulus")

# # tablet data path
server_tablet_dir_path = os.path.join(server_data_path, "Tablet")

# # Experiment info data path
server_experiment_info_dir_path = server_data_path

# # Video data path
server_camera1_dir_path = os.path.join(server_data_path, "Camera1")
server_camera2_dir_path = os.path.join(server_data_path, "Camera2")
if exp_type == "emg":
    server_camera1_fc_dir_path = os.path.join(server_camera1_dir_path, "frame_count")
    if not os.path.exists(server_camera1_fc_dir_path):
        os.mkdir(server_camera1_fc_dir_path)
        
    server_camera2_fc_dir_path = os.path.join(server_camera2_dir_path, "frame_count")
    if not os.path.exists(server_camera2_fc_dir_path):
        os.mkdir(server_camera2_fc_dir_path)
        
    # # emg data path
    server_emg_dir_path = os.path.join(server_data_path, "emg")
    
if exp_type == "mri" or exp_type == "mri_fast":
    server_mri_dri_path = os.path.join(server_data_path, "mri")
    os.mkdir(server_mri_dri_path)

    server_mri_raw_data_dri_path = os.path.join(server_mri_dri_path, "raw_data")
    if not os.path.exists(server_mri_raw_data_dri_path):
        os.mkdir(server_mri_raw_data_dri_path)
        
    server_biopack_dir_path = os.path.join(server_data_path, "biopack")
    if not os.path.exists(server_biopack_dir_path):
        os.mkdir(server_biopack_dir_path)
    
if exp_type == "emg":
    # # Calibration data path
    server_calibration_storage_path = os.path.join(server_storage_path, "Calibration_videos")

    server_calibration_data_path = os.path.join(server_calibration_storage_path, calibration_name)
    if not os.path.exists(server_calibration_data_path):
        os.mkdir(server_calibration_data_path)
    
    server_calibration_camera1_data_path = os.path.join(server_calibration_data_path, "Camera_1")
    if not os.path.exists(server_calibration_camera1_data_path):
        os.mkdir(server_calibration_camera1_data_path)
    
    server_calibration_camera2_data_path = os.path.join(server_calibration_data_path, "Camera_2")
    if not os.path.exists(server_calibration_camera2_data_path):
        os.mkdir(server_calibration_camera2_data_path)
        
    server_calibration_info_data_path = server_calibration_data_path
    if not os.path.exists(server_calibration_info_data_path):
        os.mkdir(server_calibration_info_data_path)
    
    server_calibration_cam1_fc_data_path = os.path.join(server_calibration_data_path, "Camera_1", "frame_count")
    if not os.path.exists(server_calibration_cam1_fc_data_path):
        os.mkdir(server_calibration_cam1_fc_data_path)
    
    server_calibration_cam2_fc_data_path = os.path.join(server_calibration_data_path, "Camera_2", "frame_count")
    if not os.path.exists(server_calibration_cam2_fc_data_path):
        os.mkdir(server_calibration_cam2_fc_data_path)
        
# external stroage data path
ex_st_experiment_info_dir_path = os.path.join(ex_st_data_path, "experiment_info")
ex_st_stimulus_dir_path = os.path.join(ex_st_data_path, "stimulus")
ex_st_response_dir_path = os.path.join(ex_st_data_path, "response")

if exp_type == "emg":  
    ex_st_camera_dir_path = os.path.join(ex_st_data_path, "Camera")
    ex_st_emg_dir_path = os.path.join(ex_st_data_path, "emg")
    ex_st_fc_dir_path = os.path.join(ex_st_data_path, "frame_count")
    
    ex_st_calibration_data_path = os.path.join(external_storage_path, calibration_name)
    ex_st_calibration_camera_data_path = os.path.join(ex_st_calibration_data_path, "Camera")
    ex_st_calibration_info_data_path = os.path.join(ex_st_calibration_data_path, "experiment_info")
    ex_st_calibration_fc_data_path = os.path.join(ex_st_calibration_data_path, "frame_count")
else:
    ex_st_camera_dir_path = os.path.join(external_storage_path, date + "_" + "camera" + "_" + "mri")
    
if exp_type == "mri" or exp_type == "mri_fast":
    ex_st_biopack_dir_path = os.path.join(ex_st_data_path, "biopack")
    ex_st_mri_dir_path = os.path.join(ex_st_data_path, "fmri_data")

if exp_type == "emg":
    # Copy calibration datas from external storage to server   
    file_names = os.listdir(ex_st_calibration_camera_data_path)
    for file_name in file_names:
        taget_file_path = os.path.join(ex_st_calibration_camera_data_path, file_name)
        
        if "camera1" in file_name:
            move_loc_path = os.path.join(server_calibration_camera1_data_path, file_name)
        else:
            move_loc_path = os.path.join(server_calibration_camera2_data_path, file_name)
            
        if not os.path.exists(move_loc_path):
            os.system("cp -r " + taget_file_path + " " + move_loc_path)
    
    file_names = os.listdir(ex_st_calibration_info_data_path)
    for file_name in file_names:
        taget_file_path = os.path.join(ex_st_calibration_info_data_path, file_name)
        move_loc_path = os.path.join(server_calibration_info_data_path, file_name)

        if not os.path.exists(move_loc_path):
            os.system("cp -r " + taget_file_path + " " + move_loc_path)
            
    file_names = os.listdir(ex_st_calibration_fc_data_path)
    for file_name in file_names:
        taget_file_path = os.path.join(ex_st_calibration_fc_data_path, file_name)
        if "camera1" in file_name:
            move_loc_path = os.path.join(server_calibration_cam1_fc_data_path, file_name)
        else:
            move_loc_path = os.path.join(server_calibration_cam2_fc_data_path, file_name)

        if not os.path.exists(move_loc_path):
            os.system("cp -r " + taget_file_path + " " + move_loc_path)
    
    file_names = os.listdir(ex_st_fc_dir_path)
    for file_name in file_names:
        taget_file_path = os.path.join(ex_st_fc_dir_path, file_name)
        if "camera1" in file_name:
            move_loc_path = os.path.join(server_camera1_fc_dir_path, file_name)
        else:
            move_loc_path = os.path.join(server_camera2_fc_dir_path, file_name)

        if not os.path.exists(move_loc_path):
            os.system("cp -r " + taget_file_path + " " + move_loc_path)
    
file_names = os.listdir(ex_st_experiment_info_dir_path)
for file_name in file_names:
    taget_file_path = os.path.join(ex_st_experiment_info_dir_path, file_name)
    move_loc_path = os.path.join(server_experiment_info_dir_path, file_name)

    if not os.path.exists(move_loc_path):
        os.system("cp -r " + taget_file_path + " " + move_loc_path)

# Copy stimulus data
for file_name in os.listdir(ex_st_stimulus_dir_path):
    taget_file_path = os.path.join(ex_st_stimulus_dir_path, file_name)
    move_loc_path = os.path.join(server_stimulus_dir_path, file_name)
    
    os.system("cp -r " + taget_file_path + " " + move_loc_path)

# Copy response data
for file_name in os.listdir(ex_st_response_dir_path):
    taget_file_path = os.path.join(ex_st_response_dir_path, file_name)
    move_loc_path = os.path.join(server_tablet_dir_path, file_name)
    
    os.system("cp -r " + taget_file_path + " " + move_loc_path)

# Copy camera data
for file_name in os.listdir(ex_st_camera_dir_path):
    taget_file_path = os.path.join(ex_st_camera_dir_path, file_name)
    
    if exp_type == "emg":
        if "camera1" in file_name:
            move_loc_path = os.path.join(server_camera1_dir_path, file_name)
        else:
            move_loc_path = os.path.join(server_camera2_dir_path, file_name)
    else:
        if "1_01" in file_name:
            move_loc_path = os.path.join(server_camera1_dir_path, file_name)
        else:
            move_loc_path = os.path.join(server_camera2_dir_path, file_name)
    command = "cp " + taget_file_path + " " + move_loc_path
    os.system(command)

if exp_type == "emg":
    # Copy emg data
    for file_name in os.listdir(ex_st_emg_dir_path):
        taget_file_path = os.path.join(ex_st_emg_dir_path, file_name)
        move_loc_path = os.path.join(server_emg_dir_path, file_name)

        os.system("cp -r " + taget_file_path + " " + move_loc_path)
else:
    # Copy biopack data
    for file_name in os.listdir(ex_st_biopack_dir_path):
        taget_file_path = os.path.join(ex_st_biopack_dir_path, file_name)
        move_loc_path = os.path.join(server_biopack_dir_path, file_name)

        os.system("cp -r " + taget_file_path + " " + move_loc_path)
    
    # MRI data
    for file_name in os.listdir(ex_st_mri_dir_path):
        taget_file_path = os.path.join(ex_st_mri_dir_path, file_name)
        move_loc_path = os.path.join(server_mri_raw_data_dri_path, file_name)

        os.system("cp -r " + taget_file_path + " " + move_loc_path)
    
    # Rename fmri files (MRI_name -> comb_participant_name)
    command_format = "python {source_path} -p {participant} -mp {mri_participant} -d {date} -et {exp_type}"
    command = command_format.format(source_path = os.path.join(prj_home_path, "fMRI_project", "convert_raw_data.py"),
                                    participant = participant_name,
                                    mri_participant = mri_participant_name,
                                    date = date,
                                    exp_type = exp_type)
    
    os.system(command)
    


