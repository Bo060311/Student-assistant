import os 
import sys
import random as rd
from PyQt6 import uic
from PyQt6.QtWidgets import (QPushButton, QLabel, QMainWindow, QMessageBox)

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ConvertWindow(QMainWindow):
    # FIX 1: Thêm tham số controller (mặc định là None để linh hoạt)
    def __init__(self, controller=None):
        super().__init__()
        self.controller = controller # Lưu lại tham chiếu của controller
        
        uic.loadUi(resource_path("current ui/another.ui"), self)
        
        self.announcements = ["Tính năng đang hoàn thiện","Công trình đang thi công 👷🏻","Từ từ nào"]
        
        self.btn_swap.clicked.connect(self.convert_unit)
        
        self.btn_weight.clicked.connect(lambda: self.show_message(rd.choice(self.announcements)))
        self.btn_temperature.clicked.connect(lambda: self.show_message(rd.choice(self.announcements)))
        self.btn_area.clicked.connect(lambda: self.show_message(rd.choice(self.announcements)))
        self.btn_volume.clicked.connect(lambda: self.show_message(rd.choice(self.announcements)))
        self.btn_speed.clicked.connect(lambda: self.show_message(rd.choice(self.announcements)))

    def closeEvent(self, event):#--> ghi đè để xóa sổ app khỏi bộ nhớ
        event.ignore() 
        self.hide()     

    def show_message(self, text):
        msg = QMessageBox(self)
        msg.setText(text)
        return msg.exec()
        
    def convert_unit(self):
        try:
            num = float(self.edit_input.text().strip())
        except ValueError:
            self.show_message("Vui lòng nhập một số hợp lệ!")
            return
            
        self.lbl_outputValue.setText(str(num * 3.28))