
# Common Libraries
import os
import sys
import numpy as np
import cv2
import multiprocessing
from multiprocessing import Value, Array, Manager
from threading import Timer, Thread
from ctypes import c_int
import time
from datetime import datetime
import threading
import queue
import platform
import ctypes
from time import localtime
from scipy.stats import rankdata

# Custom Libraries
import DeepProprioception_prj_info
sys.path.append(DeepProprioception_prj_info.module_path)

from sj_image_process import show_camera_spec
from sj_file_system import CsvManager

class ParallelProcessingType:
    thread = "thead"
    process = "process"

"""
Configuration
"""
is_debug = True

parallel_processing_type = ParallelProcessingType.process

cache_memory = {
    "recording_dir_path" : "",
    "participant_name" : "",
    "run" : "",
    "fps_record_time" : None
}

video_file_format = "{participant_name}_camera{camera_number}_run{run}.{video_type}"
frame_count_file_format = "{participant_name}_frame_count_camera{camera_number}"

class VideoWriteType:
    avi = "avi"
    mp4 = "mp4"

    @staticmethod
    def name(type):
        if type == VideoWriteType.avi:
            return VideoWriteType.avi
        elif type == VideoWriteType.mp4:
            return VideoWriteType.mp4

    @staticmethod
    def fourcc(type):
        # ffmpeg -codecs

        import platform

        if type == VideoWriteType.avi:
            if platform.platform().startswith("mac"):
                fourcc = cv2.VideoWriter_fourcc(*"XVID")
            elif platform.platform().startswith("Windows"):
                fourcc = cv2.VideoWriter_fourcc(*"DIVX")
        elif type == VideoWriteType.mp4:
            if platform.platform().startswith("mac"):
                fourcc = cv2.VideoWriter_fourcc(*"avc1")
            elif platform.platform().startswith("Windows"):
                fourcc = cv2.VideoWriter_fourcc(*"avc1")

        return fourcc
        
# interrupt queue
interrupt_queue = queue.Queue()

# Class
class CustomThread(Thread):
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
        logging_message(log_path = cache_memory["log_file_path"], message = "Terminated, thread id: " + str(self.get_id()) + ", Name: " + self.name)

        res = ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, ctypes.py_object(SystemExit)) 

        if res > 1: 
            ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, 0) 
            print('Exception raise failure') 

class CameraProcess(multiprocessing.Process):
    def setName(self, name):
        self.name = name

    def terminate(self) -> None:
        logging_message(log_path = cache_memory["log_file_path"], message = "Terminated, process id: " + str(self.pid) + ", Name: " + self.name)
        return super().terminate()

# Functions
def logging_message(log_path, message, log_time = None):
    if log_time == None:
        log_time = datetime.fromtimestamp(time.time())
        log_time = log_time.strftime("%Y/%m/%d, %H:%M:%S.%f")

    message_format = "({log_time}), ({participant_name}), (r{run}), {message}"
    message = message_format.format(log_time = log_time, participant_name = cache_memory["participant_name"], run = cache_memory["run"], message = message)
    print(message)
    
    if is_debug:
        f = open(log_path, 'a')
        f.write("\n" + message + "\n")
        f.close()

def ready_video(required_camera_indexes, cache_memory, camera_index, is_recording_start, is_recording_stop, camera_open_array, is_complete_config, recording_file_path, kill_window=True, video_type=VideoWriteType.mp4):
    globals()["cache_memory"] = cache_memory
    
    camera_rank_info = cache_memory["camera_rank"]
    
    # Load Camera
    if platform.platform().startswith("mac"):
        cap = cv2.VideoCapture(camera_index)
    elif platform.platform().startswith("Windows"):
        cap = cv2.VideoCapture(camera_index, apiPreference=cv2.CAP_DSHOW)

    cap.set(cv2.CAP_PROP_FPS, 30)

    print('camera{number} origin width: '.format(number = camera_rank_info[camera_index]), cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    print('camera{number} origin height: '.format(number = camera_rank_info[camera_index]), cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if platform.platform().startswith("mac"):
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    elif platform.platform().startswith("Windows"):
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    

    fourcc = VideoWriteType.fourcc(video_type)
    # cap.set(cv2.CAP_PROP_FOURCC, fourcc)

    # Camera Information
    spec = show_camera_spec(cap)
    print('camera{number} converted width: '.format(number = camera_rank_info[camera_index]), cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    print('camera{number} converted height: '.format(number = camera_rank_info[camera_index]), cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    logging_message(log_path = cache_memory["log_file_path"], message = "ready camera" + str(camera_rank_info[camera_index]) + " " + str(spec))
    
    # Video record path
    logging_message(log_path = cache_memory["log_file_path"], message = "video record path: " + recording_file_path)
    
    isColor = True

    # Save video data configuration
    videoWriter = cv2.VideoWriter(filename = recording_file_path,
                                  fourcc = fourcc,
                                  fps = spec["fps"],
                                  frameSize = (spec["frame_width"], spec["frame_height"]),
                                  isColor = isColor)
    # Check camera is opened
    if not cap.isOpened():
        logging_message(log_path = cache_memory["log_file_path"], message = "Video open failed! camera" +  str(camera_rank_info[camera_index]))
    else:
        camera_open_array[required_camera_indexes.index(camera_index)] = True
        print(np.ctypeslib.as_array(camera_open_array))

    window_title = "camera_" + str(camera_rank_info[camera_index])

    fps_perMinute = []
    frameCount_perMinute = 0
    write_frameCount = 0
    # Records video data
    while True:
        if is_complete_config.value == True:
            rec_time = time.time()
            time_date = datetime.fromtimestamp(rec_time)
            log_time = time_date.strftime("%Y/%m/%d, %H:%M:%S.%f")
            timestamp = time_date.strftime("%Y/%m/%d, %H:%M:%S")
            
            ret, frame = cap.read()
            # font = cv2.FONT_HERSHEY_COMPLEX
            # frame = cv2.putText(img=frame, text=timestamp, org=(20, 50), fontFace=font, fontScale=0.5, color=(255, 0, 0), thickness=2, lineType=cv2.LINE_AA)

            # Start recording
            if is_recording_start.value == True:
                if write_frameCount == 0:
                    cache_memory["recording_info"].write_row(["camera" + str(camera_rank_info[camera_index]) + "_recording_start_" + "run" + str(cache_memory["run"]), log_time])
                    logging_message(log_path = cache_memory["log_file_path"], message = "Start recording camera" +  str(camera_rank_info[camera_index]), log_time = log_time)

                if kill_window == False:
                    ad_frame = cv2.resize(frame, (640, 480))
                    cv2.imshow(window_title, ad_frame)
                    if (cv2.waitKey(1) & 0xFF == ord('q')):
                        break
                else:
                    pass
                
                videoWriter.write(frame)
                write_frameCount += 1
                cv2.waitKey(1)

                if not ret:
                    break                
            
                if cache_memory["fps_record_time"] == None:
                    cache_memory["fps_record_time"] = rec_time
                
                diff_time = rec_time - cache_memory["fps_record_time"]
                
                if diff_time >= 60:
                    cache_memory["fps_record_time"] = rec_time
                    
                    # It records fps per minute
                    fps_perMinute.append((log_time, frameCount_perMinute))
                    logging_message(log_path = cache_memory["log_file_path"], message = "camera: " +  str(camera_rank_info[camera_index]) +  " frameCount: " + str(frameCount_perMinute), log_time = log_time)
                    
                    frameCount_perMinute = 0
                else:
                    frameCount_perMinute += 1

                # Stop recording
                if is_recording_stop.value == True:
                    
                    cache_memory["recording_info"].write_row(["camera" + str(camera_rank_info[camera_index]) + "_recording_stop_" + "run" + str(cache_memory["run"]), log_time])
                    logging_message(log_path = cache_memory["log_file_path"], message = "Stop recording camera" +  str(camera_rank_info[camera_index]) +  " Total_frameCount: " + str(write_frameCount), log_time = log_time)
                    
                    frame_count_file_name = frame_count_file_format.format(participant_name = cache_memory["origin_participant_name"], camera_number = camera_rank_info[camera_index])
                    fps_recording_manager = CsvManager(dir_path = cache_memory["recording_info"].dir_path, 
                                                       file_name = frame_count_file_name)
                    fps_recording_manager.write_header(["time", "frame_count"])

                    fps_perMinute.append((log_time, frameCount_perMinute))

                    for fps_info in fps_perMinute:
                        t = fps_info[0]
                        frame_count = fps_info[1]
                        fps_recording_manager.write_row([t, str(frame_count)])
                    
                    break
            else:
                # pre-records
                write_frameCount = 0 
                
                ad_frame = cv2.resize(frame, (640, 480))
                cv2.namedWindow(window_title)
                cv2.imshow(window_title, ad_frame)
                if (cv2.waitKey(10) & 0xFF == ord('q')) or (is_recording_stop.value == True):
                    break
        else:
            pass

    
    cap.release()
    videoWriter.release()
    cv2.destroyAllWindows()

def start_record():
    def _change_recording_start():
        logging_message(log_path = cache_memory["log_file_path"], message = "change recording start variable")
        
        is_recording_start.value = True

        return "_change_recording_start"

    interrupt_queue.put(_change_recording_start)
    
def stop_record():
    def _change_recording_stop():
        logging_message(log_path = cache_memory["log_file_path"], message = "change recording stop variable")

        is_recording_stop.value = True

        return "_change_recording_stop"

    interrupt_queue.put(_change_recording_stop)
    
def end_camera_system():
    logging_message(log_path = cache_memory["log_file_path"], message = "end camera system!")

    is_complete_config.value = False

    for pr in processes:
        pr.terminate()

    monitoring_thread.terminate()

def monitoring_func(is_complete_config, camera_open_array, required_camera_indexes):
    while True:
        if sum(camera_open_array) == len(required_camera_indexes):
            if is_complete_config.value == False:
                is_complete_config.value = True

                logging_message(log_path = cache_memory["log_file_path"], message = "Complete camera configuration!")

            if not interrupt_queue.empty():
                method = interrupt_queue.get()

                if method() == "_change_recording_start":
                    pass
                elif method() == "_change_recording_stop":
                    break
                else:
                    pass

def check_camera_connection():
    # ffmpeg -f dshow -rtbufsize 100M -i video="Logitech HD Webcam C270" output.avi
    # ffmpeg -f dshow -rtbufsize 100M -i video="@device_pnp_\\?\usb#vid_046d&pid_0825&mi_00#7&21d2e0dd&0&0000#{65e8773d-8f56-11d0-a3b9-00a0c9223196}\{bbefb6c7-2fc4-4139-bb8b-a58bba724083}" output2.mp4

    
    # Camera 1:
    # ffmpeg -f dshow -rtbufsize 100M -i video="@device_pnp_\\?\usb#vid_046d&pid_0825&mi_00#7&1e2afdec&0&0000#{65e8773d-8f56-11d0-a3b9-00a0c9223196}\{bbefb6c7-2fc4-4139-bb8b-a58bba724083}" output1.mp4

    # Camera 2:
    # ffmpeg -f dshow -rtbufsize 100M -i video="@device_pnp_\\?\usb#vid_046d&pid_0825&mi_00#8&31d892eb&0&0000#{65e8773d-8f56-11d0-a3b9-00a0c9223196}\{bbefb6c7-2fc4-4139-bb8b-a58bba724083}" output2.mp4

    # Check connected cameras
    try:
        if platform.platform().startswith("mac"):
            os.system("ffmpeg -f avfoundation -list_devices true -i ''")
        elif platform.platform().startswith("Windows"):
            # You must install ffmpeg - https://video.stackexchange.com/questions/20495/how-do-i-set-up-and-use-ffmpeg-in-windows
            # reference: https://stackoverflow.com/questions/67061430/how-can-i-get-the-name-of-the-webcams-present-on-the-computer-in-python
            os.system("ffmpeg -list_devices true -f dshow -i dummy")
    except:
        pass
    
def ready(run_index, required_camera_indexes, origin_participant_name = "test", participant_name = "test", kill_window=True):
    # Log system
    log_file_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Data", origin_participant_name, participant_name + "_camera_log.txt")
    cache_memory["log_file_path"] = log_file_path

    # Recording info
    recording_info_dir_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Data", origin_participant_name)
    recording_file_name_format = "{participant_name}_video_recording_info"

    if not os.path.exists(recording_info_dir_path):
        os.mkdir(recording_info_dir_path)

    csv_manager = CsvManager(dir_path = recording_info_dir_path, file_name = recording_file_name_format.format(participant_name = origin_participant_name))
    csv_manager.write_header(["event_type", "time"])
    cache_memory["recording_info"] = csv_manager

    # Shared variables amonge multiple processes
    is_recording_start = Value("d", False, lock=False) # Video writer recording start
    is_recording_stop = Value("d", False, lock=False) # Video writer recording stop
    is_complete_config = Value("d", False, lock=False) # Camera configuration

    init_value = False
    camera_open_array = Array(c_int, [init_value] * len(required_camera_indexes), lock=False)

    # Initialization
    is_recording_start.value = False
    is_recording_stop.value = False
    is_complete_config.value = False

    for i in camera_open_array:
        camera_open_array[i] = init_value

    cache_memory["origin_participant_name"] = origin_participant_name
    cache_memory["participant_name"] = participant_name
    cache_memory["recording_dir_path"] = DeepProprioception_prj_info.video_dir_path
    cache_memory["run"] = str(run_index + 1)
    cache_memory["kill_window"] = kill_window
    # multiprocessing.freeze_support()    
    
    # Camera rank
    camera_rank = rankdata(required_camera_indexes)
    camera_rank_info = {}
    for camera_index, rank in zip(required_camera_indexes, camera_rank):
        camera_rank_info[camera_index] = int(rank)
    
    cache_memory["camera_rank"] = camera_rank_info
    
    
    #  
    parts = []
    for camera_index in required_camera_indexes:
        camera_number = camera_rank_info[camera_index]
        
        if platform.platform().startswith("Windows"):
            video_type = VideoWriteType.mp4
        else:
            video_type = VideoWriteType.mp4

        print("video type: ", video_type)
        recording_file_name = video_file_format.format(participant_name = cache_memory["participant_name"], run = cache_memory["run"], camera_number = str(camera_number), video_type = VideoWriteType.name(video_type))
        recording_file_path = os.path.join(cache_memory["recording_dir_path"], recording_file_name)

        if parallel_processing_type == ParallelProcessingType.process:
            part = CameraProcess(target=ready_video, args=(required_camera_indexes, cache_memory, camera_index, is_recording_start, is_recording_stop, camera_open_array, is_complete_config, recording_file_path, kill_window, video_type))
            part.setName("Process_camera" + str(camera_number))
            part.start()
            part_id = part.pid
        else:
            part = CustomThread(target=ready_video, args = (required_camera_indexes, cache_memory, camera_index, is_recording_start, is_recording_stop, camera_open_array, is_complete_config, recording_file_path, kill_window, video_type))
            part.setName("Thread_camera" + str(camera_index))
            part.start()
            part_id = part.get_id()

            time.sleep(2)
            # anonymous-namespace'::SourceReaderCB::~SourceReaderCB terminating async callback
        logging_message(log_path = cache_memory["log_file_path"], message = "Start process pid: " + str(part_id))
        parts.append(part)
        
    # Save shared variables
    globals()["is_recording_start"] = is_recording_start
    globals()["is_recording_stop"] = is_recording_stop
    globals()["is_complete_config"] = is_complete_config
    globals()["camera_open_array"] = camera_open_array
    globals()["processes"] = parts

    # Run Monitoring process thread
    t1 = CustomThread(target=monitoring_func, args = (is_complete_config, camera_open_array, required_camera_indexes))
    t1.start()
    globals()["monitoring_thread"] = t1

if __name__ == "__main__":
    required_camera_indexes = [0,1]
    
    check_camera_connection()

    kill_window = True
    ready(required_camera_indexes = required_camera_indexes, run_index=0, origin_participant_name = "test", participant_name="test", kill_window = kill_window)

    start_record_timer = Timer(10, start_record)
    start_record_timer.start()

    stop_record_timer = Timer(25, stop_record)
    stop_record_timer.start()

    end_camera_system_timer = Timer(30, end_camera_system)
    end_camera_system_timer.start()
