import json
import os
import sys
from datetime import datetime as dt

# FIX 1: Import trực tiếp class Fernet để giải mã dữ liệu
from cryptography.fernet import Fernet
from PyQt6 import uic
# Thêm QThread và pyqtSignal để xử lý đa luồng an toàn
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import QLabel, QMainWindow, QMessageBox, QPushButton
from google import genai


# Hàm lấy đường dẫn cho tài nguyên ĐÓNG GÓI BÊN TRONG EXE
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# Hàm lấy đường dẫn cho file ĐỌC GHI BÊN NGOÀI EXE
def get_json_path():
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    data_dir = os.path.join(base_dir, "data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    return os.path.join(data_dir, "user_data.json")


# --- LUỒNG PHỤ XỬ LÝ CHAT GEMINI ---
class GeminiThread(QThread):
    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    finished_signal = pyqtSignal()

    def __init__(self, user_message):
        super().__init__()
        self.user_message = user_message

    def run(self):
        none = b"1rSk0v6OUIXGpD3ROD878abbcV3kVm3A6O2UOGYGn9Q="
        none2 = b"gAAAAABqI2wOvzRaL7J6kFzC0Xis7mw8ffMBLIIs90CZB7kmmDnOPKFedWuQv-LGuqrqXj4vlJNmJ1WBVnt-3JJnh0l4FLZz0a33nc6xxjAtUHx8-fyHrn5zb2CakINumw3GBSfHWeqP"

        try:
            # Bây giờ lệnh này đã chạy mượt mà vì Fernet đã được import
            cipher = Fernet(none)
            api_key = cipher.decrypt(none2).decode()

            # Khởi tạo và gọi AI
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=self.user_message,
            )
            self.response_received.emit(response.text)
        except Exception as e:
            # In lỗi ra terminal trong lúc dev để dễ kiểm tra nếu khóa API hết hạn
            print(f"Gemini API Error: {e}")
            self.error_occurred.emit("Lỗi kết nối hoặc API không hợp lệ")
        finally:
            self.finished_signal.emit()


# --- GIAO DIỆN CHÍNH ---
class MenuWindow(QMainWindow):

    # FIX 2: Thêm tham số controller để đồng bộ với file main.py tập trung
    def __init__(self, controller=None):
        super().__init__()
        self.controller = controller  # Lưu lại tham chiếu của controller

        uic.loadUi(resource_path("current ui/menu.ui"), self)
        self.current_name = ""
        self.todo = []

        # Kết nối sự kiện nút bấm chuyển stackedWidget
        self.btnTasks.clicked.connect(
            lambda: self.stackedWidget.setCurrentIndex(0)
        )
        self.btnChat.clicked.connect(
            lambda: self.stackedWidget.setCurrentIndex(1)
        )
        self.btnTools.clicked.connect(
            lambda: self.stackedWidget.setCurrentIndex(2)
        )
        self.btnSendChat.clicked.connect(self.ask_ai)
        self.btnAddTask.clicked.connect(self.add_task)
        self.listWidgetTasks.itemClicked.connect(self.delete_task_on_click)

    def load_task(self, task):
        for i in task:
            self.listWidgetTasks.addItem(i)

    def find_username(self, email):
        json_path = get_json_path()

        if not os.path.exists(json_path):
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump([], f)

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for i in data:
            if i.get("email") == email:
                self.current_name = i.get("name", "")
                break

        self.profileName.setText(self.current_name)

    def ask_ai(self):
        question = str(self.inputChat.text().strip())
        if not question:
            return

        self.chatView.append("User: " + question)
        self.inputChat.setText("")

        self.btnSendChat.setEnabled(False)
        self.btnSendChat.setText("Sending")

        self.ai_thread = GeminiThread(question)

        self.ai_thread.response_received.connect(self.on_ai_response)
        self.ai_thread.error_occurred.connect(self.on_ai_error)
        self.ai_thread.finished_signal.connect(self.on_ai_finished)

        self.ai_thread.start()

    def on_ai_response(self, text):
        self.chatView.append("AI assistant: " + text + "\n")

    def on_ai_error(self, error_msg):
        self.chatView.append("AI assistant: " + error_msg)

    def on_ai_finished(self):
        self.btnSendChat.setEnabled(True)
        self.btnSendChat.setText("Send")

    def show_message(self, text):
        msg = QMessageBox(self)
        msg.setWindowTitle("Thông báo")
        msg.setText(text)
        return msg.exec()

    def check_date(self, n):
        try:
            dt.strptime(n, "%d/%m/%Y")
            return True
        except ValueError:
            return False

    def add_task(self):
        task = self.inputTaskTitle.text().strip()
        describtion = self.inputTaskDesc.text().strip()
        deadline = self.inputTaskDate.text().strip()

        if not task or not deadline:
            self.show_message("Không được để trống please!")
            return

        if "/" in deadline and deadline.count("/") == 2:
            day_check = self.check_date(deadline)
            if day_check:
                self.inputTaskTitle.setText("")
                self.inputTaskDesc.setText("")
                self.inputTaskDate.setText("")
                if not describtion:
                    describtion = "None"
                data_temp = f"Nhiệm vụ:{task} \n Mô tả:{describtion} \n Hạn chót:{deadline}"
                self.listWidgetTasks.addItem(data_temp)

                json_path = get_json_path()

                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                for user in data:
                    if user.get("name") == self.current_name:
                        if "tasks" not in user:
                            user["tasks"] = []
                        user["tasks"].append(data_temp)
                        break

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
            else:
                self.show_message("Ngày tháng bị lỗi, kiểm tra lại lịch")
        else:
            self.show_message("Vui lòng nhập ngày tháng năm hợp lệ")

    def delete_task_on_click(self, item):
        row = self.listWidgetTasks.row(item)
        delete_task = self.listWidgetTasks.item(row).text()

        json_path = get_json_path()

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for user in data:
            if user.get("name") == self.current_name:
                if "tasks" in user and delete_task in user["tasks"]:
                    user["tasks"].remove(delete_task)
                break

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        self.listWidgetTasks.takeItem(row)