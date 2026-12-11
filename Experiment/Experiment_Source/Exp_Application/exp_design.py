
"""
Common Libraries
"""
import numpy as np
import sys
import os
import time
import string
from collections.abc import Iterable
import random

"""
Custom libaries
"""
import DeepProprioception_prj_info
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)

application_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Source", "Exp_Application")
sys.path.append(application_path)

from Type_helper import Exp_type
from Psychopy_util import Intermediater, Input_interface_manager, Psy_display_manager, CsvManager, Event_manager
from Psychopy_util import Text_st_unit, Sequence_st_bundle, St_Package, ISI_st_unit

from sj_font import get_font_paths
from sj_util import get_random_sample_in_codes, sample_lever
from sj_sequence import is_same
from sj_file_system import str_join

"""
Constants
"""  
setting_const = {
    "run_length" : 4,
    "exp_type" : 0,
    "stimulus_color" : [0,0,0],
    "is_flip_Horiz" : False,
    "text_height" : 1.5,
    "is_capture_stim" : False
}

stimulus_color = [0,0,0] # Stimulus color

source_path = os.path.join(DeepProprioception_prj_info.prj_home_path, "Experiment", "Experiment_Data")

"""
Fonts
"""
font_path, font_name = get_font_paths(DeepProprioception_prj_info.font_dir_path, "DejaVuSerif")
font_name = "DejaVu Serif" # 서체관리에서 지정한 font 이름이어야함

# functions
def get_alphabet():
    """
    Get Alphabet character
    """
    alphabet_list = list(string.ascii_lowercase)

    # type == Exp_type.exp_type_mri_fast:

    if setting_const["exp_type"] == Exp_type.exp_type_mri:
        exclude_chracters1 = ["f", "i", "j", "k", "t", "x"]  # not one stroke character
        exclude_chracters2 = ["l", "v", "y", "w", "r", "c", "n", "h", "q", "b"]
    else:
        exclude_chracters1 = []
        exclude_chracters2 = []
    
    for c in exclude_chracters1:
        alphabet_list.remove(c)

    for c in exclude_chracters2:
        alphabet_list.remove(c)
    
    if Exp_type.is_test(setting_const["exp_type"]):
        alphabet_list = ["a", "b", "c", "d"]
        # alphabet_list = ['a', 'd', 'e', 'g', 'm', 'o', 'p', 's', 'u', 'z']
    
    return alphabet_list

def get_chracter_ordinaries(alphabet_list, target_ordinary_count_per_run):
    """
    get character ordinary  from permutation characters

    :param alphabet_list: alphabet list ex) ['a', 'b']
    :param target_ordinary_count_per_run: how many extract alphabet ordinary ex) 1

    return: character ordinaries
    """

    """
    Random Sampling version
    """
    selected_alphabet_ordinaries = []
    while True:

        alphabet_ordinary = np.array(get_random_sample_in_codes(len(alphabet_list),
                                                       alphabet_list,
                                                       np.ones(len(alphabet_list)).astype(int)))

        duplicated_count = sum(list(map(lambda selected_alphabet_ordinary: is_same(alphabet_ordinary, selected_alphabet_ordinary),
                 selected_alphabet_ordinaries)))

        if duplicated_count >= 1:
            # duplicated 되면 continue
            continue
        elif alphabet_ordinary[0] == alphabet_ordinary[-1]:
            # 한 character가 인접하게 배열되지 않도록함
            continue
        else:
            selected_alphabet_ordinaries.append(alphabet_ordinary)

        if len(selected_alphabet_ordinaries) == target_ordinary_count_per_run:
            break

    return list(map(lambda x: list(x), selected_alphabet_ordinaries))

class Experiment:
    def __init__(self,
                 monitor_size,
                 is_full_screen,
                 ready_keys,
                 start_keys,
                 stop_keys,
                 data_dir_path,
                 participant_name,
                 exp_type):
        """
        Setting Data
        """
        self.data_dir_path = data_dir_path
        self.participant_name = participant_name
        self.ready_keys = ready_keys
        self.exp_type = exp_type

        """
        Display and interface Setting
        """
        self.intermediater = Intermediater()
        
        if Exp_type.is_use_watcom(exp_type):
            devices = Input_interface_manager.device_keyboard
        else:
            devices = Input_interface_manager.device_keyboard + "|" + Input_interface_manager.device_mouse

        self.interface = Input_interface_manager(start_keys = start_keys,
                                                 stop_keys = stop_keys,
                                                 intermediater = self.intermediater,
                                                 devices = devices,
                                                 mouse_event_pooling_interval = 0.01)

        self.display_manager = Psy_display_manager(intermediater=self.intermediater, is_flip_Horiz = setting_const["is_flip_Horiz"])
        self.display_manager.open_window(size=monitor_size, color=[-1, -1, -1], is_full_screen=is_full_screen)

        self.intermediater.set_input_interface_manager(self.interface)
        self.intermediater.set_display_manager(self.display_manager)

        self.start_time = time.time()

        def log_showing(type, stimulus, showing_time):
            # ["Step", "Event_Type", "Stimulus", "display_seconds", "start_seconds"]
            self.stimulus_csv_manager.write_row([self.display_manager.current_step, type, stimulus, showing_time, time.time() - self.start_time])

            if self.after_showing_stim_callback != None:
                self.after_showing_stim_callback()

        self.display_manager.set_stimulus_showing_handler(log_showing)

        """
        callback
        """
        self.start_run_callback = None
        self.end_run_callback = None
        self.end_experiment_callback = None
        self.load_callback = None
        self.stop_exp_callback = None
        self.after_showing_stim_callback = None

    def setting_log(self, iteration):
        stimulus_file_name = str_join([self.participant_name, "run" + str(iteration + 1), "stimulus"])
        self.stimulus_csv_manager = CsvManager(dir_path = self.data_dir_path,
                                               file_name = stimulus_file_name)  # start from 1
        self.stimulus_csv_manager.write_header(
            ["Step", "Event_Type", "Stimulus", "display_seconds", "start_seconds"])
        
        if not Exp_type.is_use_watcom(self.exp_type):
            response_file_name = str_join([self.participant_name, "run" + str(iteration + 1), "response"])
            self.response_csv_manager = CsvManager(dir_path = self.data_dir_path,
                                                   file_name = response_file_name)  # start from 1
            self.response_csv_manager.write_header(["Time", "X", "Y"])

    def wait_pkg(self, pkgs, iteration, addition_end_proc = None):
        self.setting_log(iteration)

        # Wait until start signal is inputted
        return_value = self.display_manager.wait_start(iteration = iteration,
                                                       ready_keys = self.ready_keys,
                                                       stop_keys = self.interface.stop_keys,
                                                       load_callback = self.load_callback,
                                                       ready_callback = self.ready_callback,
                                                       stop_exp_callback = self.stop_exp_callback)

        def start():
            self.start_time = time.time()

            # start pkg callback
            if self.start_run_callback != None:
                self.start_run_callback(self.start_time, iteration)

            def end_proc():
                self.stimulus_csv_manager.write_row([-1, "End", "End", 0, time.time() - self.start_time])
                if addition_end_proc != None:
                    addition_end_proc()

            self.display_manager.show_packages_with_step_counting(pkgs=pkgs,
                                                                  end_process=end_proc)
            self.interface.monitoring()
        if return_value == True:
            start()

    def wait_blocks(self, blocks, iteration):
        """
        :param blocks: list of package
        :param iteration: start block index
        """
        def end():
            if iteration+1 < len(blocks):
                # 기존꺼 멈추고
                self.interface.set_is_stop_monitoring(True)

                # end pkg callback
                if self.end_run_callback != None:
                    self.end_run_callback(time.time(), iteration)

                # 새로 실행
                self.wait_blocks(blocks, iteration+1)
            else:
                # 실험이 완전 끝난경우
                self.display_manager.show_stimulus(Text_st_unit("+", showing_time=0))

                # end pkg callback
                if self.end_run_callback != None:
                    self.end_run_callback(time.time(), iteration)

                if self.end_experiment_callback != None:
                    self.end_experiment_callback(time.time())
                    
        self.wait_pkg(pkgs=blocks[iteration],
                      iteration=iteration,
                      addition_end_proc=end)

    def set_callback(self, callback_type, func):
        """
        Setting callback function

        :param callback_type: start_run, end_run
        :param func: callback function
        """
        if func == None:
            return

        if callback_type == "start_run":
            self.start_run_callback = func
        elif callback_type == "end_run":
            self.end_run_callback = func
        elif callback_type == "end_experiment":
            self.end_experiment_callback = func
        elif callback_type == "load":
            self.load_callback = func
        elif callback_type == "ready":
            self.ready_callback = func
        elif callback_type == "stop_exp":
            def stop():
                func()

                self.display_manager.close_window()
            self.interface.set_stop_process(stop)
            self.stop_exp_callback = stop
        elif callback_type == "after_showing_stim":
            self.after_showing_stim_callback = func

    def set_load_callback(self, load_callback):
        self.load_callback = load_callback

def make_blocks(chracter_ordinaries,
                loading_time,
                alphabet_showing_time,
                rest_time,
                target_ordinary_count_per_run,
                run_count = 1):
    """
    :param chracter_ordinaries: character orders
    :param loading_time: Exp delay time (float)
    :param alphabet_showing_time: What time do you want to show stimulus to partcipant (float)
    :param rest_time: What time do you want to rest partcipant (float)
    :param target_ordinary_count_per_run: (int) # fmri block: 4, behavior block: 6, character set counts per run ex) ["a", "b"], ["b", "a"] is 2
    """

    run_bundles = []
    for run_index in range(0, run_count):
        first_ISI = Sequence_st_bundle([ISI_st_unit("+", showing_time=loading_time)], ISI_interval=0)

        # set bundle
        alphabet_stims = []
        for t_simulation in range(0, target_ordinary_count_per_run):
            ordinary_index = run_index * target_ordinary_count_per_run + t_simulation

            character_ordinary = chracter_ordinaries[ordinary_index]
            if not isinstance(rest_time, Iterable):
                for alphabet in character_ordinary:
                        alphabet_stim = Sequence_st_bundle([Text_st_unit(text=alphabet,
                                                                        showing_time=alphabet_showing_time,
                                                                        fontFiles=[font_path],
                                                                        font=font_name.split(".")[0],
                                                                        text_height=setting_const["text_height"])],
                                                        ISI_interval=rest_time)
                        alphabet_stims.append(alphabet_stim)
            else:
                rest_times = rest_time[ordinary_index]

                assert len(rest_times) == len(character_ordinary), "must match rest_time and character ordinary"
                for alphabet, r_t in zip(character_ordinary, rest_times):
                    alphabet_stim = Sequence_st_bundle([Text_st_unit(text=alphabet,
                                                                        showing_time=alphabet_showing_time,
                                                                        fontFiles=[font_path],
                                                                        font=font_name.split(".")[0],
                                                                        text_height=setting_const["text_height"])],
                                                        ISI_interval=r_t)
                    alphabet_stims.append(alphabet_stim)

        bundles = [first_ISI] + alphabet_stims
        run_bundles.append(bundles)

    blocks = []
    for r_b in run_bundles:
        blocks.append([St_Package(bundles=r_b, bundle_intervals=[0], interval_text="Empty")])
    return blocks

def run(participant_name,
        exp_type,
        data_dir_path,
        start_run_callback = None,
        end_run_callback = None,
        end_exp_callback = None,
        stop_exp_callback = None,
        load_callback = None,
        ready_callback = None,
        monitor_width = 300,
        monitor_height = 300,
        is_full_screen = False):
    """
    :param participant_name: participant name
    :param experiment_type: experiment type (ex: Exp_type.exp_type_mri, Exp_type.exp_type_test, Exp_type.exp_type_outside_mri)

    :param start_run_callback: callback procedure to call this function when a run is started
    :param end_run_callback: callback procedure to call this function when a run is ended
    :param end_exp_callback: callback procedure to call this function when the experiment is ended
    :param stop_exp_callback: callback procedure to call this function when the experiment is stopped
    :param load_callback: callback procedure to call this function when the experiment is loaded
    :param ready_callback: callback procedure to call this function when the experiment is ready
    """
    
    setting_const["exp_type"] = exp_type

    # Set constants
    if exp_type == Exp_type.exp_type_mri:
        loading_time = 7.5
        alphabet_showing_time = 2.5
        rest_time = 15.5
        target_ordinary_count_per_run = 4
        setting_const["is_flip_Horiz"] = False
        setting_const["run_length"] = 4

        alphabet_list = get_alphabet()
    elif exp_type == Exp_type.exp_type_mri_fast:
        # mri sequence 하나당 13분 + 6초 정도로 세팅하면 될듯
        loading_time = 7.5
        alphabet_showing_time = 2.5
        
        target_ordinary_count_per_run = 4
        setting_const["is_flip_Horiz"] = False
        setting_const["run_length"] = 3

        alphabet_list = get_alphabet()

        min_rest = 2
        max_rest = 8
        mean_rest = 5
        round_digit = 1

        n_alphabet = len(alphabet_list)

        # sim
        n_sim = 100
        n_sample = int(setting_const["run_length"] * target_ordinary_count_per_run)

        # rest time은 block 마다 존재하도록...
        sim_rest_times = []
        for _ in range(n_sim):
            sim_rest_times.append(sample_lever(min_v = min_rest, 
                                               max_v = max_rest, 
                                               mean_v = mean_rest, 
                                               size = n_alphabet, 
                                               round_digit = round_digit))
        sim_rest_times = np.array(sim_rest_times)
        
        # ideal total rest time
        sim_rest_sum = np.sum(sim_rest_times, axis = 1)
        id_total_rest_time = np.sum([mean_rest for _ in range(n_alphabet)])
        
        # diff between sim_rest and ideal rest
        diff_rest_times = sim_rest_sum - id_total_rest_time
        
        # candidate_samples
        sampling_time_diff_threshold = 2
        candidate_samples_bool = np.abs(diff_rest_times) < sampling_time_diff_threshold 
        
        candidate_sample_indexes = np.where(candidate_samples_bool == True)[0]

        assert len(candidate_sample_indexes) >= n_sample, "please retry rest time simulation"
        # sampling without replacement
        sampling_indexes = random.sample(list(candidate_sample_indexes), n_sample)

        rest_time = sim_rest_times[sampling_indexes]
        print("mean rest time: ", np.mean(rest_time))

        start_set_i = 0
        for run_i in range(setting_const["run_length"]):
            last_set_i = start_set_i + target_ordinary_count_per_run

            total_session_time = np.sum(np.repeat(alphabet_showing_time, n_alphabet * target_ordinary_count_per_run))
            total_rest_time = np.sum(rest_time[start_set_i: last_set_i])
            total_run_time = loading_time + total_session_time + total_rest_time

            print("total run time: ", total_run_time)

            start_set_i = last_set_i
        
        session_time = np.sum(np.repeat(alphabet_showing_time, n_alphabet * target_ordinary_count_per_run))
        ideal_rest_time = np.sum(np.repeat(mean_rest, n_alphabet * target_ordinary_count_per_run))
        print("ideal run time: ", loading_time + session_time + ideal_rest_time)

    elif Exp_type.is_emg_exp(exp_type):
        loading_time = 7.5
        alphabet_showing_time = 2.5
        rest_time = 1.5
        target_ordinary_count_per_run = 6
        setting_const["is_flip_Horiz"] = False
        setting_const["run_length"] = 4

        alphabet_list = get_alphabet()
    elif Exp_type.is_test(exp_type):
        loading_time = 3
        alphabet_showing_time = 2
        rest_time = 2
        target_ordinary_count_per_run = 1
        setting_const["is_flip_Horiz"] = False
        setting_const["run_length"] = 2
        
        alphabet_list = get_alphabet()

    print("exp type: ", exp_type)
    print("target_ordinary_count_per_run: ", target_ordinary_count_per_run)
    print("alphabet: ", alphabet_list)
    
    get_chracter_ordinaries(["a", "b", "c", "d"], 2)

    chracter_ordinaries = get_chracter_ordinaries(alphabet_list, target_ordinary_count_per_run * setting_const["run_length"])

    blocks = make_blocks(chracter_ordinaries=chracter_ordinaries,
                         loading_time = loading_time,
                         alphabet_showing_time = alphabet_showing_time,
                         rest_time = rest_time,
                         run_count = setting_const["run_length"],
                         target_ordinary_count_per_run = target_ordinary_count_per_run)
    
    exp = Experiment(monitor_size=[monitor_width, monitor_height],
                     is_full_screen = is_full_screen,
                     data_dir_path = data_dir_path,
                     participant_name = participant_name,
                     ready_keys=["r"],
                     start_keys=["s"],
                     stop_keys=["p"],
                     exp_type = exp_type)
                     
    exp.set_callback("ready", ready_callback)
    exp.set_callback("start_run", start_run_callback)
    exp.set_callback("end_experiment", end_exp_callback)
    exp.set_callback("stop_exp", stop_exp_callback)

    def ended_callback(run_end_time, run_iteration):
        if end_run_callback != None:
            end_run_callback(run_end_time, run_iteration)

            if setting_const["is_capture_stim"]:
                screenshot_path = os.path.join(data_dir_path, f"stim_screen_r{run_iteration + 1}_.jpg")
                exp.display_manager.win.saveMovieFrames(screenshot_path)
                print("save stimulus screen shot:", screenshot_path)
                
        # Delay can be occurred, because making csv file to response data is heavy loaded work.
        for time, pos in zip(exp.mouse_time_buffer, exp.mouse_pos_buffer):
            exp.response_csv_manager.write_row([time, pos[0], pos[1]])

        exp.mouse_time_buffer = []
        exp.mouse_pos_buffer = []

    def loaded_callback():
        event_manager = Event_manager(is_active_mouse_input = True)

        exp.mouse_time_buffer = []
        exp.mouse_pos_buffer = []

        def mouse_input_handler(mousePos, current_stimulus):
            exp.mouse_time_buffer += [time.time() - exp.start_time]
            exp.mouse_pos_buffer += [mousePos]

        event_manager.set_mouse_input_handler(mouse_input_handler)

        exp.event_manager = event_manager
        exp.intermediater.set_event_manager(event_manager)

        if load_callback != None:
            load_callback()

    def after_showing_stim_callback():
        if setting_const["is_capture_stim"]:
            exp.display_manager.win.getMovieFrame('front')

    exp.set_callback("end_run", ended_callback)
    exp.set_callback("load", loaded_callback)
    exp.set_callback("after_showing_stim", after_showing_stim_callback)
    exp.wait_blocks(blocks=blocks,
                    iteration=0)



