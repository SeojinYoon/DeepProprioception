import sys
import os
import time

from DeepProprioception_prj_info import prj_home_path, module_path
sys.path.append(prj_home_path)
sys.path.append(module_path)

path = os.path.join(prj_home_path, "Experiment", "Experiment_Source", "Exp_Application", "Execution_files")
sys.path.append(path)

import tkinter as tk
import exe_camera_calibration
import exe_test_stim
import exe_emg_stim
import exe_fmri_stim
import exe_camera_server
import exe_visual_stim
import exe_emg_stim_watcom
from sj_arduino import connected_ports, Comm_arduino

# create project

cache = {}
cache["participant"] = None
cache["port"] = str(0)
cache["is_use_cam"] = None
cache["is_use_ard"] = None
cache["is_use_emg"] = None

def save_name(event):
    print("saved name: ", name.get())

    cache["participant"]=name.get()
    print(cache["participant"])
    
def save_port(event):
    index=port_list.curselection()
    cache["port"]=port_list.get(index[0])[0]
    print(cache["port"])

def save_status():
    ard=ard_var.get()
    emg=emg_var.get()
    cam=cam_var.get()
    watcom=watcom_var.get()
    #print(ard, emg, cam)

    cache["is_use_cam"] = "y" if cam == 1 else "n"
    cache["is_use_ard"] = "y" if ard == 1 else "n"
    cache["is_use_emg"] = "y" if emg == 1 else "n"
    cache["is_use_watcom"] = "y" if watcom == 1 else "n"

def cp():
    cp_window=tk.Toplevel(window)
    
    cp_window.title("Create Project")
    cp_window.geometry("250x400+650+200")
    cp_window.resizable(0,0)
    
    nameLabel=tk.Label(cp_window, text = "Participant Name", justify="left")
    nameLabel.place(x=10, y=10)
    
    global name
    
    name=tk.Entry(cp_window, width=20)
    name.bind("<KeyRelease>", save_name)
    name.place(x=15, y=30)
    
    ard_check=tk.Checkbutton(cp_window, text="Arduino", variable=ard_var)
    emg_check=tk.Checkbutton(cp_window, text="EMG system", variable=emg_var)
    cam_check=tk.Checkbutton(cp_window, text="Camera server", variable=cam_var)
    watcom_check=tk.Checkbutton(cp_window, text="Watcom", variable=watcom_var)

    ard_check.place(x=20, y=60)
    emg_check.place(x=20, y=90)
    cam_check.place(x=20, y=120)
    watcom_check.place(x=20, y=150)
    
    portsLabel=tk.Label(cp_window, text="Connected Ports", justify="left")
    portsLabel.place(x=20, y=180)
    
    global port_list
    
    connected_port_result = connected_ports()

    port_list = tk.Listbox(cp_window, selectmode='browse', height=5)
    for i, port in enumerate(connected_port_result):
        port_list.insert(i, port)

    if len(connected_port_result) == 0:
        port_list.insert(0, "no port")

    port_list.yview()
    port_list.bind("<<ListboxSelect>>", save_port)
    port_list.place(x=20, y=200)

    save=tk.Button(cp_window, text="Save", bg="white", command=save_status)
    save.place(x=100, y=300)
    
    
    '''
    dateLabel=tk.Label(cp_window, text="Date", justify="left")
    dateLabel.place(x=10, y=60)
    
    date=tk.Entry(cp_window, width=20)
    date.place(x=15, y=80)
    
    runNumberLabel=tk.Label(cp_window, text="First Run number", justify="left")
    runNumberLabel.place(x=10, y=110)
    
    firstRunNumber=0
    runNumber=tk.Label(cp_window, bd=5, bg="white", width=3)
    runNumber.place(x=15, y=130)
    runNumber.config(text=str(firstRunNumber))
    
    typeLabel=tk.Label(cp_window, text="Type", justify="left")
    typeLabel.place(x=150, y=130)
    types=tk.Label(cp_window, text="EMG\nMRI", justify="left", bd=5, bg="white")
    types.place(x=150, y=150)
    '''

# laser testing
    
def test_laser():
    cache["arduino"].write_read("s")
    
def lt():
    comm_arduino = Comm_arduino(port = cache["port"])
    time.sleep(2) # wait for connecting to arduno...

    cache["arduino"] = comm_arduino

    lt_window=tk.Toplevel(window)
    
    lt_window.title=("Laser Testing")
    lt_window.geometry("300x100+650+200")
    lt_window.resizable(0,0)
    
    def on_close():
        comm_arduino.close()
        lt_window.destroy()

    lt_window.protocol("WM_DELETE_WINDOW", on_close)

    laser_btn=tk.Button(lt_window, text="Test Start", width=10, padx=3, pady=3, bg="white", command=test_laser)
    laser_btn.place(x=20, y=10)

# EMG experiment
    
def start_EMG():
    if cache["is_use_watcom"] == "y":
        exe_emg_stim_watcom.run_emg_stim_app(participant_name = cache["participant"], is_use_camera_server = cache["is_use_cam"], is_use_emg = cache["is_use_emg"])
    else:
	    exe_emg_stim.run_emg_stim_app(participant_name = cache["participant"], is_use_camera_server = cache["is_use_cam"], is_use_emg = cache["is_use_emg"])

def ee():
    ee_window=tk.Toplevel(window)
    
    ee_window.title=("EMG experiment")
    ee_window.geometry("300x150+650+200")
    ee_window.resizable(0,0)
    
    start=tk.Button(ee_window, text="Start", width=7, padx=3, pady=5, background="white", command=start_EMG)
    
    start.place(x=40, y=30)
    
    label=tk.Label(ee_window, text="Start: click start button\n" + "Stop: input key 'q' in the psychopy application", justify="left")
    label.place(x=10, y=80)
    
# EMG testing    
    
def start_EMG_test():
    exe_test_stim.run_test_stim_app(participant_name = cache["participant"], 
                                    is_use_camera_server = cache["is_use_cam"], 
                                    is_use_arduino = cache["is_use_ard"], 
                                    arduino_port = cache["port"], 
                                    is_use_emg = cache["is_use_emg"], 
                                    is_use_watcom = cache["is_use_watcom"])

def et():
    et_window=tk.Toplevel(window)
    
    et_window.title=("EMG testing")
    et_window.geometry("300x100+650+200")
    et_window.resizable(0,0)
    
    start=tk.Button(et_window, text="Strat", width=7, padx=3, pady=5, background="white", command=start_EMG_test)
    start.place(x=40, y=30)

# Calibration
    
def ready_cal():
	exe_camera_calibration.run_camera_calibration_app(cache["participant"])
    
def cb():
    cb_window=tk.Toplevel(window)
    
    cb_window.title=("Calibration")
    cb_window.geometry("300x150+650+200")
    cb_window.resizable(0,0)
    
    ready=tk.Button(cb_window, text="Ready", width=7, padx=3, pady=5, background="white", command=ready_cal)
    ready.place(x=40, y=30)
    
    label=tk.Label(cb_window, text="Ready: click ready button\n" + "Start: input s in prompt \n" + "Stop: input z in prompt", justify="left")
    label.place(x=10, y=80)

# MRI experiment 
    
def start_MRI():
    exe_fmri_stim.run_fmri_stim_app(cache["participant"], 
                                    cache["is_use_ard"], 
                                    cache["port"])
def start_MRI_fast():
    exe_fmri_stim.run_fmri_fast_stim_app(cache["participant"], 
                                         cache["is_use_ard"], 
                                         cache["port"])

def me():
    me_window=tk.Toplevel(window)
    
    me_window.title=("MRI experiment")
    me_window.geometry("300x150+650+200")
    me_window.resizable(0,0)
    
    start=tk.Button(me_window, 
                    text="Strat", 
                    width=7, 
                    padx=3,
                    pady=5,
                    background="white", 
                    command=start_MRI)
    start.place(x=40, y=30)
    
    fast_start=tk.Button(me_window, text="Strat_fast", 
                         width=7, 
                         padx=3, 
                         pady=5, 
                         background="white", 
                         command=start_MRI_fast)
    fast_start.place(x=150, y=30)

    label=tk.Label(me_window, 
                   text="Start: click start button\n" + "Stop: input key 'q' in the psychopy application", 
                   justify="left")
    label.place(x=10, y=80)

# Camera Server

def cs():
    exe_camera_server.check_camera_connection()
    
# Main Window

window=tk.Tk()

ard_var=tk.IntVar()
emg_var=tk.IntVar()
cam_var=tk.IntVar()
watcom_var=tk.IntVar()

window.title("GUIpDraw")
window.geometry("600x180+500+200")
window.resizable(0, 0)

cameraServer=tk.Button(window, text="Camera Server", overrelief="solid", width=15, background="white", padx=5, pady=5, command=cs)
createProject=tk.Button(window, text="Create Project", overrelief="solid", width=20, background="white", padx=5, pady=5, command=cp)
laserTesting=tk.Button(window, text="Laser testing", overrelief="solid", width=15, background="white", padx=5, pady=5, command=lt)
emgExperiment=tk.Button(window, text="EMG Experiment", overrelief="solid", width=15, background="white", padx=5, pady=5, command=ee)
emgTesting=tk.Button(window, text="EMG testing", overrelief="solid", width=15, background="white", padx=5, pady=5, command=et)
calibration=tk.Button(window, text="Calibration", overrelief="solid", width=15, background="white", padx=5, pady=5, command=cb)
mriExperiment=tk.Button(window, text="MRI Experiment", overrelief="solid", width=15, background="white", padx=5, pady=5, command=me)

cameraServer.place(x=50, y=60)
createProject.place(x=180, y=10)
laserTesting.place(x=200, y=60)
emgExperiment.place(x=350, y=60)
emgTesting.place(x=50, y=110)
calibration.place(x=200, y=110)
mriExperiment.place(x=350, y=110)

window.mainloop()

#print(participant, port, ard, emg, cam)
'''
    camera_calibration = -1
    exp_type_test = 0
    exp_type_mri = 1
    exp_type_outside_mri = 2
    exp_type_visual_test = 3
'''