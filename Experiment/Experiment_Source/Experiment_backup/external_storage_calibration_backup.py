
"""
This file works for making partcipant's fmri data

"""

import os
from datetime import date
import argparse
import DeepProprioception_prj_info

prj_home_path = DeepProprioception_prj_info.prj_home_path

def calibration_backup(working_directory, today_date):


    print("working_dir_path: ", working_directory)
    print("Date: ", today_date)
    calibration_dir_path = os.path.join(working_directory, "DeepProprioception", today_date + "_" + "calibration")
    # os.makedirs(calibration_dir_path, exist_ok= True)
    # if not os.path.exists(calibration_dir_path):
    #     os.mkdir(calibration_dir_path)
    print(calibration_dir_path)
    os.system("mkdir {}".format(calibration_dir_path))

    calibration_exp_info_dir_path = os.path.join(calibration_dir_path, "experiment_info")
    if not os.path.exists(calibration_exp_info_dir_path):
        os.mkdir(calibration_exp_info_dir_path)

    calibration_frame_count_dir_path = os.path.join(calibration_dir_path, "frame_count")
    if not os.path.exists(calibration_frame_count_dir_path):
        os.mkdir(calibration_frame_count_dir_path)

    calibration_camera_dir_path = os.path.join(calibration_dir_path, "Camera")
    if not os.path.exists(calibration_camera_dir_path):
        os.mkdir(calibration_camera_dir_path)

    print("calibration directory is made completely")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("-w", "--working_directory", type=str, required=True)
    parser.add_argument("-d", "--date", type=str, required=True)

    args = parser.parse_args()

    working_directory = args.working_directory
    today_date = args.date

    # working_dir_path = input("Input external storage home path \n") # os.getcwd()
    # today_date = input("Enter Date\n")

    print("working_dir_path: ", working_directory)
    print("Date: ", today_date)
    calibration_dir_path = os.path.join(working_directory, "DeepProprioception", today_date + "_" + "calibration")
    # os.makedirs(calibration_dir_path, exist_ok= True)
    # if not os.path.exists(calibration_dir_path):
    #     os.mkdir(calibration_dir_path)
    print(calibration_dir_path)
    os.system("mkdir {}".format(calibration_dir_path))

    calibration_exp_info_dir_path = os.path.join(calibration_dir_path, "experiment_info")
    if not os.path.exists(calibration_exp_info_dir_path):
        os.mkdir(calibration_exp_info_dir_path)

    calibration_frame_count_dir_path = os.path.join(calibration_dir_path, "frame_count")
    if not os.path.exists(calibration_frame_count_dir_path):
        os.mkdir(calibration_frame_count_dir_path)

    calibration_camera_dir_path = os.path.join(calibration_dir_path, "Camera")
    if not os.path.exists(calibration_camera_dir_path):
        os.mkdir(calibration_camera_dir_path)

    print("calibration directory is made completely")
