import json
import os
import sys
import webbrowser
from PyQt6 import uic
from PyQt6.QtWidgets import QLabel, QMainWindow, QMessageBox, QPushButton


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# Hàm lấy đường dẫn file JSON nằm ngoài đời thực (cạnh file .exe)
def get_json_path():
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    # Đảm bảo thư mục data được tự động tạo nếu chưa tồn tại
    data_dir = os.path.join(base_dir, "data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    return os.path.join(data_dir, "user_data.json")


class SignUpWindow(QMainWindow):

    # FIX 1: Nhận thêm tham số controller truyền sang từ main.py
    def __init__(self, controller):
        super().__init__()
        self.controller = controller  # Lưu lại tham chiếu của controller

        uic.loadUi(resource_path("current ui/sign_upv2.ui"), self)
        self.create_account.clicked.connect(self.new_account)
        self.helplink.clicked.connect(self.help)

    def show_message(self, text):
        msg = QMessageBox(self)
        msg.setWindowTitle("Thông báo")
        msg.setText(text)
        return msg.exec()

    def new_account(self):
        name = self.full_name.text().strip()
        email = self.email.text().strip()
        password = self.password.text()


        if name == "" or email == "" or password == "":
            self.show_message("Không được để trống ô nào!")
            return
        elif email.count("@") != 1 or not ".com" in email:
            self.show_message("Lỗi định dạng email")
            return
        elif len(password) < 8:
            self.show_message("Mật khẩu quá ngắn, cần mật khẩu mạnh hơn")
            return
        elif any(i.isdigit() for i in name):
            self.show_message(
                "Trong tên không được chứa các ký tự khác trừ chữ cái"
            )
            return

        #Đọc file JSON an toàn
        json_path = get_json_path()
        data = []

        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []

        for user in data:
            if user.get("email") == email:
                self.show_message("Tài khoản đã được tạo")
                return

        # setup dữ liệu
        data_input = {
            "name": name,
            "email": email,
            "password": password,
            "tasks": [],
        }

        data.append(data_input)

        try:
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)

            self.show_message("Đã đăng ký thành công")

            self.full_name.setText("")
            self.email.setText("")
            self.password.setText("")

            #chuyển hướng quay về màn hình đăng nhập
            if self.controller:
                self.controller.show_signin(self)

        except Exception as e:
            self.show_message("Lỗi không thể ghi vào cơ sở dữ liệu")

    def help(self):
        webbrowser.open(
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=RDdQw4w9WgXcQ&start_radio=1"
        )