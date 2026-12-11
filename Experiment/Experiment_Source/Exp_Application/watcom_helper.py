

# Common Libraries
import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

# Custom Libraries
import DeepProprioception_prj_info
sys.path.append(DeepProprioception_prj_info.prj_home_path)
sys.path.append(DeepProprioception_prj_info.module_path)

import sj_qt

def run(event_proc, load_callback):
    app = QApplication(sys.argv)
    parent_rect = app.desktop().frameGeometry()

    watcom_win = sj_qt.Watcom(parent_rect=parent_rect,
                              width=parent_rect.width(),
                              height=parent_rect.height(),
                              is_drawing=False,
                              sampling_move_interval=0)
    watcom_win.set_opacity(0.5)
    watcom_win.setWindowFlag(Qt.WindowType.FramelessWindowHint) # 상단 메뉴바 가리기

    watcom_win.set_event_interface(event_proc)

    watcom_win.show_withCallback(load_callback)

    app.exec_()

if __name__ == "__main__":
    def event_proc(win, event_type, x, y, pressure):
        print(win, event_type, x, y, pressure)

    def load_complete(is_loaded):
        if is_loaded:
            print("PCC")
    run(event_proc, load_complete)
