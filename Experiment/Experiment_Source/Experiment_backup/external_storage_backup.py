
"""
This file works for making partcipant's fmri data

"""

import os
from datetime import date
import argparse

"""
parser = argparse.ArgumentParser()

parser.add_argument("-w", "--working_directory", type=str, required=True)
parser.add_argument("-p", "--participant_name", type=str, required=True)
parser.add_argument("-d", "--date", type=str, required=True)
parser.add_argument("-t", "--type", type=str, required=True)

args = parser.parse_args()

working_dir_path = args.working_directory
participant_name = args.participant_name
today_date = args.date
exp_type = args.type
"""

def backup(working_dir_path, participant_name, today_date, exp_type):
	print("working_dir_path: ", working_dir_path)
	print("Date: ", today_date)
	print("participant_name: ", participant_name)
	print("exp_type: ", exp_type)

	comb_participant_name = today_date + "_" + participant_name + "_" + exp_type

	deepPropriopceion_path = os.path.join(working_dir_path, "DeepProprioception")
	participant_dir_path = os.path.join(deepPropriopceion_path, comb_participant_name)
	if not os.path.exists(participant_dir_path):
		os.mkdir(participant_dir_path)

	if exp_type == "mri" or exp_type == "mri_fast":
		biopack_dir_path = os.path.join(participant_dir_path, "biopack")
		if not os.path.exists(biopack_dir_path):
			os.mkdir(biopack_dir_path)

		fmri_dir_path = os.path.join(participant_dir_path, "fmri_data")
		if not os.path.exists(fmri_dir_path):
			os.mkdir(fmri_dir_path)

		camera_dir_path = os.path.join(deepPropriopceion_path, today_date + "_" + "camera" + "_" + "mri")
		if not os.path.exists(camera_dir_path):
			os.mkdir(camera_dir_path)
		
	if exp_type == "emg":
		camera_dir_path = os.path.join(participant_dir_path, "Camera")
		if not os.path.exists(camera_dir_path):
			os.mkdir(camera_dir_path)

		emg_dir_path = os.path.join(participant_dir_path, "emg")
		if not os.path.exists(emg_dir_path):
			os.mkdir(emg_dir_path)

		frame_count_dir_path = os.path.join(participant_dir_path, "frame_count")
		if not os.path.exists(frame_count_dir_path):
			os.mkdir(frame_count_dir_path)

	stimulus_dir_path = os.path.join(participant_dir_path, "stimulus")
	if not os.path.exists(stimulus_dir_path):
		os.mkdir(stimulus_dir_path)

	response_dir_path = os.path.join(participant_dir_path, "response")
	if not os.path.exists(response_dir_path):
		os.mkdir(response_dir_path)

	experiment_info_dir_path = os.path.join(participant_dir_path, "experiment_info")
	if not os.path.exists(experiment_info_dir_path):
		os.mkdir(experiment_info_dir_path)
		
	print(comb_participant_name + " data directory is made completely")
	print(participant_dir_path)
