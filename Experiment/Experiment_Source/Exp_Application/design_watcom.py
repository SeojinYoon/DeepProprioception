
"""
Common Libraries
"""
import time
import os
import sys
import numpy as np
from datetime import datetime
import platform
from threading import Timer
import pyautogui
if not platform.platform().startswith("mac"):
    from win32gui import GetWindowText, GetForegroundWindow

# Parallel Computing 
import multiprocessing
from multiprocessing import Process, Value, Array
from ctypes import c_double, c_int
import threading
from threading import Thread
import psutil
from screeninfo import get_monitors
import ctypes

"""
Custom libraries
"""
import DeepProprioception_prj_info
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)

application_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(application_path)

from sj_file_system import CsvManager, str_join
import exp_design, watcom_helper
from Type_helper import Exp_type
from sj_macro import find_process
import Exp_client
from sj_arduino import Comm_arduino
from config import get_exp_participant_name

data_dir_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Data")

"""
Args
"""
today_date = datetime.now()
today_date = today_date.strftime("%Y%m%d")

exp_type = Exp_type.change_type(int(sys.argv[3]))

origin_participant_name = str_join([today_date, sys.argv[1], Exp_type.name(exp_type)])
log_dir_path = os.path.join(data_dir_path, origin_participant_name)
if not os.path.exists(log_dir_path):
    os.makedirs(log_dir_path)

## to prevent duplicate data
participant_name = get_exp_participant_name(data_dir_path = data_dir_path,
                                            today_date = today_date, 
                                            unique_name = sys.argv[1], 
                                            experiment_type = exp_type,
                                            iteration=0)

is_use_camera_server = True if str(sys.argv[2]) == "y" else False
camera_server_host = sys.argv[4]
camera_server_port = int(sys.argv[5])

is_use_arduino = True if sys.argv[6] == "y" else False
arduino_port = sys.argv[7]

is_use_emg = True if sys.argv[8] == "y" else False
emg_name, emg_proces_id = None, None
if is_use_emg:
    emg_name, emg_proces_id = find_process("EMG")

# Print info
is_full_screen = False
monitor_width = get_monitors()[0].width 
monitor_height = get_monitors()[0].height 

print("participant_name: ", participant_name)
print("exp_type: ", Exp_type.name(exp_type))

print("is_full_screen: ", is_full_screen)
print("monitor_width: ", monitor_width)
print("monitor_height: ", monitor_height)

print("is_use_camera_server: ", is_use_camera_server)
print("camera server host: ", camera_server_host)
print("camera server port: ", camera_server_port)

print("is_use_arduino: ", is_use_arduino)
print("Arduino_port: ", arduino_port)

print("EMGworks: ", emg_name, "pid: ", emg_proces_id)

# Paths 
if platform.platform().startswith("mac"):
    foremost_script_path = os.path.join(application_path, "foremost_process_mac.scpt")
elif platform.platform().startswith("Windows"):
    foremost_script_path = os.path.join(application_path, "foremost_process_windows.vbs")

# Cache
experiment_info_file_format = "{participant_name}_experiment_info"
arduino_info_file_format = "{participant_name}_arduino_info"

cache = {}
experiment_csv_manager = CsvManager(dir_path = log_dir_path, file_name = experiment_info_file_format.format(participant_name = origin_participant_name))
experiment_csv_manager.write_header(["event_type", "time"])
cache["experiment_csv_manager"] = experiment_csv_manager

if is_use_arduino:
    arduino_csv_manager = CsvManager(dir_path = log_dir_path, file_name = arduino_info_file_format.format(participant_name = origin_participant_name))
    arduino_csv_manager.write_header(["event_type", "time"])
    cache["arduino_csv_manager"] = arduino_csv_manager

# Camera Communication
if is_use_camera_server:
    Exp_client.connect(host = camera_server_host, port = camera_server_port)

class Monitoring_thread(Thread):
    def get_id(self): 
        # returns id of the respective thread 
        if hasattr(self, '_thread_id'): 
            return self._thread_id 
        for id, thread in threading._active.items(): 
            if thread is self: 
                return id
                
    def setName(self, name):
        self.name = name

    def terminate(self): 
        thread_id = self.get_id() 

        res = ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, ctypes.py_object(SystemExit)) 

        if res > 1: 
            ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, 0) 
            print('Exception raise failure') 


"""
Window State
"""
NOTHING_STATE = 0 # Nothing
PSYCHOPY_STATE = 1 # Psychopy foremost
WATCOM_STATE = 2 # Watcom qt foremost
LOAD_STATE = 3 # load state
WRITE_DATA_START_STATE = 4
WRITE_DATA_COMPLETE_STATE = 5 # Write data completed state

def monitoring_window(foremost_psychopy,
                      foremost_qt_watcom,
                      window_state,
                      is_run_start,
                      is_run_end,
                      run_iteration,
                      tablet_event_types,
                      tablet_record_times,
                      tablet_record_x,
                      tablet_record_y,
                      tablet_record_pressure,
                      is_psychopy_loaded,
                      is_watcom_loaded):
    """
    Determining what process is located foremost in window

    :param foremost_psychopy: procedure of foremost psychopy process
    :param foremost_qt_watcom: procedure of foremost watcom process
    :param window_state: foremost state of window
        NOTHING_STATE: Nothing
        PSYCHOPY_STATE: foremost experiment design
        WATCOM_STATE: foremost watcom

    :param is_run_start: experiment start(Boolean)
    :param is_run_end: experiment end(Boolean)
    :param run_iteration: run count(int)

    :param tablet_event_types: recording of tablet event
    :param tablet_record_times: recording of time when event is occurred
    :param tablet_record_x: recording of pen x position
    :param tablet_record_y: recording of pen y position
    :param tablet_record_pressure: recording of pen pressure
    """
    while True:
        if window_state.value == WATCOM_STATE:
            foremost_qt_watcom()
            window_state.value = NOTHING_STATE

            # invalidate
            init_value = -11
            tablet_event_array = np.ctypeslib.as_array(tablet_event_types)
            for i in range(len(tablet_event_array)):
                tablet_event_types[i] = init_value
                tablet_record_times[i] = init_value
                tablet_record_x[i] = init_value
                tablet_record_y[i] = init_value
                tablet_record_pressure[i] = init_value

        elif window_state.value == PSYCHOPY_STATE:
            foremost_psychopy()
            window_state.value = NOTHING_STATE

            if is_run_end.value == True:
                window_state.value = WRITE_DATA_START_STATE

                response_file_name = str_join([participant_name, "run" + str(int(run_iteration.value) + 1), "response"])
                csv_manager = CsvManager(dir_path=log_dir_path,
                                         file_name=response_file_name)  # start from 1
                csv_manager.write_header(["Event_Type", "Time", "X", "Y", "Pressure"])

                init_value = -11

                tablet_event_array = np.ctypeslib.as_array(tablet_event_types)
                tablet_record_array = np.ctypeslib.as_array(tablet_record_times)
                tablet_x_array = np.ctypeslib.as_array(tablet_record_x)
                tablet_y_array = np.ctypeslib.as_array(tablet_record_y)
                tablet_pressure_array = np.ctypeslib.as_array(tablet_record_pressure)

                tablet_event_array = tablet_event_array[tablet_event_array != init_value]
                tablet_record_array = tablet_record_array[tablet_record_array != init_value]
                tablet_x_array = tablet_x_array[tablet_x_array != init_value]
                tablet_y_array = tablet_y_array[tablet_y_array != init_value]
                tablet_pressure_array = tablet_pressure_array[tablet_pressure_array != init_value]

                # Records to CSV
                for i in range(len(tablet_event_array)):
                    event_type = tablet_event_array[i]
                    event_time = tablet_record_array[i]
                    x = tablet_x_array[i]
                    y = tablet_y_array[i]
                    pressure = tablet_pressure_array[i]

                    csv_manager.write_row([event_type, event_time, x, y, pressure])

                window_state.value = WRITE_DATA_COMPLETE_STATE
        elif window_state.value == LOAD_STATE:
            if is_psychopy_loaded.value == True and is_watcom_loaded.value == True:
                foremost_psychopy()
                window_state.value = NOTHING_STATE
        else:
            pass

def run_psychopy(is_getting_tablet_event,
                 iteration,
                 run_start_time,
                 window_state,
                 is_run_start,
                 is_run_end,
                 is_psychopy_loaded,
                 watcom_process_id):
    """
    Run experiment design

    :param is_getting_tablet_event: Signal for getting tablet event
    :param iteration: run iteration(int)
    :param run_start_time: run start time
    :param window_state: window state(NOTHING_STATE, PSYCHOPY_STATE, WATCOM_STATE)
    :param is_run_start: is_run_start(boolean)
    :param is_run_end: is_run_end(boolean)
    :param is_psychopy_loaded: To check psychopy window is loaded (boolean)
    """

    # Arduino
    if is_use_arduino:
        arduino = Comm_arduino(port=arduino_port, baudrate=9600) # /dev/cu.usbmodem14201, COM3
    else:
        arduino = None

    def ready_callback(run_iteration):
        """
        Callback procedure when the experiment readys
        """

        print("Ready!!")
        if is_use_emg:
            print("foremost emg")
            os.system("wscript " + foremost_script_path + " " + str(emg_proces_id))
            
            time.sleep(0.5)

            os.system("wscript " + foremost_script_path + " " + str(emg_proces_id))

        if is_use_camera_server:
            Exp_client.exp_info(origin_participant_name = origin_participant_name,
                                participant_name = participant_name,
                                run_index = run_iteration)

    def start_run_callback(start_time, iter):
        """
        Callback procedure when a run starts

        :param start_time: start time
        :param iter: run count
        """
        print("run start callback")
        
        # Common variable control
        is_getting_tablet_event.value = True
        iteration.value = iter
        run_start_time.value = start_time
        window_state.value = WATCOM_STATE
        is_run_start.value = True
        is_run_end.value = False

        # Send start signal
        run_number = int(iter) + 1

        print("run start callback")
        
        log_time = datetime.fromtimestamp(start_time)
        log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

        cache["experiment_csv_manager"].write_row(["experiment_start_" + "run" + str(run_number), log_time])

        # Start camera
        if is_use_camera_server:
            Exp_client.video_recording_start(run_number)
        
        # Send start signal
        if is_use_arduino:
            send_exp_start_time = datetime.fromtimestamp(time.time())
            send_exp_start_log_time = send_exp_start_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

            arduino.write_read("s")

            cache["arduino_csv_manager"].write_row(["send_start_signal_" + "run" + str(run_number), send_exp_start_log_time])

            print("emg recording starts", send_exp_start_log_time)

    def stop_exp_callback():
        """
        Callback procedure when experiment stops
        """
        if is_use_camera_server:
            Exp_client.end_camera_system()
            time.sleep(0.5)
            Exp_client.disconnect()

        print("is wait?")
        while window_state.value == WRITE_DATA_START_STATE and is_run_end.value == True:
            print("Waiting until data recording is completed")

            time.sleep(1)
        print("wait end")

        watcom_pr = psutil.Process(int(watcom_process_id.value))
        print("watcom_pr pid: ", int(watcom_process_id.value))

        for child in watcom_pr.children(recursive=True):
            child.kill()
            print("kill")
        watcom_pr.kill()

        current_process_id = os.getpid()
        psychopy_pr = psutil.Process(int(current_process_id))
        print("psychopy_pr pid: ", int(psychopy_pr.pid))

        for child in psychopy_pr.children(recursive=True):
            child.kill()
            print("kill")
        psychopy_pr.kill()

    def end_run_callback(end_time, iteration):
        """
        Callback procedure when a run ends
        """
        print("run end callback")

        # Common variable control
        is_getting_tablet_event.value = False
        run_start_time.value = 0
        window_state.value = PSYCHOPY_STATE
        is_run_start.value = False
        is_run_end.value = True

        # Log
        run_number = int(iteration) + 1

        log_time = datetime.fromtimestamp(end_time)
        log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")
        cache["experiment_csv_manager"].write_row(["experiment_end_" + "run" + str(run_number), log_time])
        
        # Stop camera
        if is_use_camera_server:
            Exp_client.video_recording_stop(run_number)
        
        if is_use_camera_server:
            end_camera = Timer(10, Exp_client.end_camera_system)
            end_camera.start()
            
        # Send stop signal
        if is_use_arduino:
            send_exp_stop_log_time = datetime.fromtimestamp(time.time())
            send_exp_stop_log_time = send_exp_stop_log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

            arduino.write_read("z")

            cache["arduino_csv_manager"].write_row(["send_stop_signal_" + "run" + str(run_number), send_exp_stop_log_time])

            print("emg recording stop", send_exp_stop_log_time)

    def load_callback():
        """
        Callback procedure when the experiment loads
        """
        is_psychopy_loaded.value = True
        print("Psychopy is loaded!!")

    exp_design.run(participant_name = participant_name,
                   exp_type = exp_type,
                   data_dir_path=log_dir_path,
                   start_run_callback = start_run_callback,
                   ready_callback = ready_callback,
                   end_run_callback = end_run_callback,
                   stop_exp_callback = stop_exp_callback,
                   load_callback=load_callback,
                   monitor_width = monitor_width,
                   monitor_height = monitor_height,
                   is_full_screen = is_full_screen)


def run_qt_watcom(is_getting_tablet_event,
                  run_start_time,
                  tablet_event_types,
                  tablet_record_times,
                  tablet_record_x,
                  tablet_record_y,
                  tablet_record_pressure,
                  is_watcom_loaded,
                  is_first_pen_event):
    """
    Run watcom

    :param is_getting_tablet_event: Signal for getting tablet event
    :param run_start_time: run start time
    :param tablet_event_types: tablet event
    :param tablet_record_times: tablet event time
    :param tablet_record_x: tablet pen recording x
    :param tablet_record_y: tablet pen recording y
    :param tablet_record_pressure: tablet pen recording pressure
    :param is_watcom_loaded: To check watcom window is loaded (boolean)
    :param is_first_pen_event: To check first pen event is occurred
    """

    def watcom_event_proc(win, event_type, x, y, pen_pressure):
        if is_first_pen_event.value == True:
            is_first_pen_event.value = False
        else:
            pass

        tablet_event_array = list(np.ctypeslib.as_array(tablet_event_types))

        init_value = -11
        target_index = tablet_event_array.index(init_value)

        tablet_event_types[target_index] = event_type
        tablet_record_times[target_index] = time.time() - run_start_time.value
        tablet_record_x[target_index] = x
        tablet_record_y[target_index] = y
        tablet_record_pressure[target_index] = pen_pressure

    def load_callback():
        """
        This function is callbed when the watcom window is loaded completely
        """
        is_watcom_loaded.value = True
        print("watcom loading completed")

    watcom_helper.run(event_proc=watcom_event_proc, load_callback=load_callback)

def run():
    multiprocessing.freeze_support()

    """
    Variables to check each process is loaded
    """
    is_psychopy_loaded = Value("d", False)
    is_watcom_loaded = Value("d", False)

    """
    Shared variables for communicating with other processes
    """
    is_getting_tablet_event = Value("d", False)
    run_iteration = Value("d", 0) # Run iteration
    run_start_time = Value(c_double, 0) # To record start time when run is started
    is_run_start = Value("d", False) # To check experiment's run is started
    is_run_end = Value("d", False) # To check experiment's run is ended

    window_state = Value("d", LOAD_STATE)

    is_first_pen_event = Value("d", True) # To check first pen event is occured

    """
    process ids
    """
    watcom_process_id = Value("d", 0)

    """
    dummy variable
    """
    init_value = -11
    dummy_count = 100000

    """
    tablet records
    """
    tablet_event_types = Array(c_int, [init_value] * dummy_count, lock=False)
    tablet_record_times = Array(c_double, [init_value] * dummy_count, lock=False)
    tablet_record_x = Array(c_int, [init_value] * dummy_count, lock=False)
    tablet_record_y = Array(c_int, [init_value] * dummy_count, lock=False)
    tablet_record_pressure = Array(c_int, [init_value] * dummy_count, lock=False)

    """
    Process
    - Psychopy(Experiment design)
    - Watcom(Tablet recording)
    """
            
    watcom_process = Process(target=run_qt_watcom, args=(is_getting_tablet_event,
                                                        run_start_time,
                                                        tablet_event_types,
                                                        tablet_record_times,
                                                        tablet_record_x,
                                                        tablet_record_y,
                                                        tablet_record_pressure,
                                                        is_watcom_loaded,
                                                        is_first_pen_event))
    watcom_process.start()
    watcom_process_id.value = watcom_process.pid
    
    psychopy_process = Process(target=run_psychopy, args=(is_getting_tablet_event,
                                                         run_iteration,
                                                         run_start_time,
                                                         window_state,
                                                         is_run_start,
                                                         is_run_end,
                                                         is_psychopy_loaded,
                                                         watcom_process_id,))
    psychopy_process.start()
    
    print("psychopy pid: ", psychopy_process.pid)
    print("watcom pid: ", watcom_process.pid)

    """
    Foremost function
    """

    def foremost_psychopy():
        print("foremost psychopy", "pid: ", str(psychopy_process.pid))

        if platform.platform().startswith("mac"):
            os.system("osascript " + foremost_script_path + " " + str(psychopy_process.pid))
        else:
            os.system("wscript " + foremost_script_path + " " + str(psychopy_process.pid))

    def foremost_qt_watcom():
        print("foremost watcom", "pid: ", str(watcom_process.pid))

        if platform.platform().startswith("mac"):
            os.system("osascript " + foremost_script_path + " " + str(watcom_process.pid))
        else:
            os.system("wscript " + foremost_script_path + " " + str(watcom_process.pid))

    monitoring_thread = Monitoring_thread(target=monitoring_window, args=(foremost_psychopy,
                                                foremost_qt_watcom,
                                                window_state,
                                                is_run_start,
                                                is_run_end,
                                                run_iteration,
                                                tablet_event_types,
                                                tablet_record_times,
                                                tablet_record_x,
                                                tablet_record_y,
                                                tablet_record_pressure,
                                                is_psychopy_loaded,
                                                is_watcom_loaded, ))

    monitoring_thread.start()

    psychopy_process.join()
    watcom_process.join()

    monitoring_thread.terminate()

if __name__ == "__main__":
    run()
