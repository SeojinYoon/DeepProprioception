# Exprmental code

This project's experiment consists of two parts - (fmri, emg)

When we do fmri experiment, we need to communicate with arduino which receives start and stop signal to trigger laser module.
When we do emg experiment, we need to communicate two system. One is arduino which receives start and stop sginal to trigger laser module and the other is camera server which receives start and stop signal. \
When the camera server receives start signal, the server launch cameras and when the server receives stop signal, the server orders stop camera recording.

## Dependency

1. Install ffmpeg before running experiment.

- ffmpeg install guide: https://www.wikihow.com/Install-FFmpeg-on-Windows

2. Make conda environment using yml

The enviroments are in conda env directory.

- If you use mac, make conda environment using environment.yml in conda env/Mac
- If you use mac, make conda environment using environment.yml in conda env/Windows

Enter command

conda env create --file=environment.yml

3. Install font

The fonts is in Experiment/Font directory. Install these fonts.

4. Modify source DeepProproception_prj_info.py

You have to modify path following your computer's configuration.

- prj_home_path: This path is DeepProprioception project home path
- font_dir_path: This path is installed font location of your computer
- video_dir_path: This path is location of recording video

5. Copy DeepProproception_prj_info.py to your default conda packages

- Execute command, conda activate [conda env]
- Execute command, python
- import sys
- sys.path
- You can find your default site_packages path
- copy DeepProproception_prj_info.py to site_packages path

6. Setup watcom driver

https://www.wacom.com/ko-kr/getting-started/wacom-intuos

## Run experiment

There are many files in Experiment/Experiment_Source/Exp_Application/Execution_files

### Camera server

- exe_camera_server.py: Run this code for operating camera server

### Calibaration

- exe_camera_calibration.py: Run this code for calibration

### Visual stimulation files

- exe_emg_stim.py: Run this code when you do emg experiment
- exe_fmri_sysm.py: Run this code when you do fmri experiment
- exe_test_stim.py: Run this code when you do test experiment
- exe_visual_stim.py: General file

Run code like python exe_emg_stim.py


# Collecting the data

After the experiment, the data will be scattered among the multiple devices used. We will see here the data to collect and where to store them.

## EMG study
| **Data type** 	| **Where to collect** 	| **Eventual collection steps** 	| **File format** 	|
|---	|---	|---	|---	|
| EMG data 	| *Main computer* : Experiment/Experiment_data 	| Check the data on the Delsys software for eventual disconnection. 	| .csv 	|
| Video recordings 	| *Secondary computer* : DeepProprioception/../Video_recording 	| Check video durations and size 	| .mp4 	|
| Experiment information 	| *Main computer* : Experiment/Experiment_data 	| None 	| .csv 	|
| Arduino information 	| *Main computer* : Experiment/Experiment_data 	| None 	| .csv 	|
| Tablet data 	| *Main computer* : Experiment/Experiment_data 	| None 	| .csv 	|
| Stimulus data 	| *Main computer* : Experiment/Experiment_data 	| None 	| .csv 	|
| Calibration videos 	| *Secondary Computer* : DeepProprioception/../Video_recording 	| Check video duration and size 	| .mp4 	|
| Calibration recording infos 	| *Main Computer* : Experiment/Experiment_data 	| None 	| .csv 	|
| Calibration arduino infos 	| *Main Computer* : Experiment/Experiment_data 	| None  	| .csv 	|

## MRI study
| **Data type** 	| **Where to collect** 	| **Eventual collection steps** 	| **File format** 	|
|---	|---	|---	|---	|
| MRI data 	| SKK computer in 3rd floor 	| Unknown by Andy 	| DICOM 	|
| Video recordings 	| Video recording device 	| * Right click and select Playback<br>* Select cameras<br>* Cut videos from start to end of the experimental day<br>* Backup the videos on a USB key in .mp4 format** 	| .mp4 	|
| Physiological data 	| SKK computer in 3T MRI room 	| * Export the results in txt files on the Biopack software 	| .txt 	|
| Experimental info 	| Main computer : DeepProprioception/Experiment/Experiment_data 	| None 	| .csv 	|
| Stimulus info 	| Main computer : DeepProprioception/Experiment/Experiment_data 	| None 	| .csv 	|
| Tablet data 	| Main computer : DeepProprioception/Experiment/Experiment_data 	| None 	| .csv 	|

There are multiple programs to extract the data on an external device that you can find on `Experiment/Experiment_Source/Experiment_backup`.

## Store the data
You will need to store the data in `/mnt/sdb2/DeepDraw/Projects/[PROJECT_NAME]`. You first need to create a project, in  `/mnt/sdb2/DeepDraw/Projects` you can run the command:
```
bash create_project.sh -n [NAME] -d [DATE (YYYYMMDD)] -t [TYPE (mri | emg)]
```

You can copy the data from an external storage to the server with the python program `cp_data_ex_storage_to_server.py` in `/mnt/sdb2/DeepDraw/Projects`.
