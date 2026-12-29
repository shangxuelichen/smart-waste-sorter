import onnxruntime as ort
import onnx
import cv2
import numpy as np
from pathlib import Path
import os
import serial
import time
import sys
import warnings
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import QThread, pyqtSignal, Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap
if __package__:
    from .nms import nms
    from .UI2 import Ui_Form
else:
    from nms import nms
    from UI2 import Ui_Form

warnings.filterwarnings("ignore", category=DeprecationWarning)

APP_DIR = Path(__file__).resolve().parent
MODEL = APP_DIR.parent / "models" / "best20250320.onnx"


class Inference:
    def __init__(self, thread: int, model_path: str):
        self.thread = thread
        self.model_path = model_path
        self.input_name = None
        self.output_name = None
        self.onnx_session = None
        self.model = None
        self.__load_model()
        self.__init_model()

    def __load_model(self):
        """加载ONNX模型"""
        try:
            self.model = onnx.load(self.model_path)
        except Exception as e:
            print(f"Error loading model: {e}")
            sys.exit(1)

    def __init_model(self):
        """初始化ONNX推理会话"""
        try:
            session_options = ort.SessionOptions()
            provider = ['CPUExecutionProvider']
            self.onnx_session = ort.InferenceSession(self.model.SerializePartialToString(),
                                                     providers=provider,
                                                     session_options=session_options)
            self.input_name = self.onnx_session.get_inputs()[0].name
            self.out_name = self.onnx_session.get_outputs()[0].name
        except Exception as e:
            print(f"Error initializing model: {e}")
            sys.exit(1)

    def __preprocess(self, img: np.ndarray):
        """对输入图像进行预处理"""
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (640, 640))
        img = img.transpose((2, 0, 1))
        img = img.astype(np.float32) / 255.0
        img = np.expand_dims(img, axis=0)
        return img

    def infer(self, img: np.ndarray):
        """进行推理"""
        try:
            h, w = img.shape[:2]
            img = self.__preprocess(img)
            output = self.onnx_session.run([self.out_name], {self.input_name: img})[0]
            result = nms(output, 0.65, 0.5, 0.25)
            if result is None:
                return []
            processed_result = []
            for item in result:
                item[:4] *= [w / 640, h / 640, w / 640, h / 640]
                confidence = item[4]
                label = item[5]
                processed_result.append((confidence, label, item[0], item[1], item[2], item[3]))  # Add bbox coordinates
            return processed_result
        except Exception as e:
            print(f"Error during inference: {e}")
            return []


def find_servo_port():
    """查找可用的串口"""
    port = os.environ.get("SORTER_PORT", "/dev/ttyACM0")
    return port if os.path.exists(port) else None


class SerialThread(QThread):
    new_data = pyqtSignal(str)
    stop_program = pyqtSignal()  # New signal to stop the program

    def __init__(self, ser):
        super().__init__()
        self.ser = ser
        self.running = True
        self.counters = {
            "recyclable": 0,
            "hazardous": 0,
            "kitchen": 0,
            "other": 0
        }
        self.total_count = 0

    def run(self):
        """线程运行的逻辑"""
        last_line = ""
        while self.running:
            if not self.ser.in_waiting:
                self.msleep(10)
                continue
            response = self.ser.readline().decode('utf-8', errors='replace').strip()
            if response == "Fully loaded":
                self.new_data.emit("Fully loaded")
                self.stop_program.emit()  # Emit signal to stop the program
                break  # Exit the loop to stop the thread
            elif response == "Servo Done":
                last_line = "Servo Done"
                continue
            elif last_line == "Servo Done":
                if response in self.counters:
                    self.counters[response] += 1
                    self.total_count += 1
                    self.new_data.emit(f"{self.total_count}    class: {response}   number: {self.counters[response]}  OK!")
                last_line = ""
            else:
                last_line = ""


class InferenceThread(QThread):
    update_ui = pyqtSignal(str)
    results_ready = pyqtSignal(list)
    inference_done = pyqtSignal()
    update_frame_signal = pyqtSignal(QImage)  # 用于更新摄像头视频帧（显示在video1）

    def __init__(self, cap, inference, serial_thread):
        super().__init__()
        self.cap = cap
        self.inference = inference
        self.serial_thread = serial_thread
        self.running = True

    def run(self):
        """线程运行的逻辑"""
        while self.running:
            success, img = self.cap.read()
            if not success:
                self.update_ui.emit("无法读取图像，请检查摄像头连接。")
                break

            # 获取推理结果
            results = self.inference.infer(img)

            # 将检测框及置信度绘制到图像上
            img_with_boxes = self.draw_boxes(img, results)

            # 更新摄像头图像到video1控件
            self.update_frame_signal.emit(self.convert_cv_to_qimage(img_with_boxes))

            self.results_ready.emit(results)
            self.inference_done.emit()

    def stop(self):
        """停止线程"""
        self.running = False

    def convert_cv_to_qimage(self, cv_img):
        """将OpenCV图像转换为QImage"""
        try:
            height, width, channel = cv_img.shape
            bytes_per_line = 3 * width
            qimg = QImage(cv_img.data, width, height, bytes_per_line, QImage.Format_RGB888)
            return qimg.rgbSwapped()
        except Exception as e:
            print(f"Error converting image to QImage: {e}")
            return None

    def draw_boxes(self, img, results):
        """在图像上绘制检测框和置信度"""
        for confidence, label, x1, y1, x2, y2 in results:
            # 绘制矩形框
            cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            # 绘制置信度文本
            cv2.putText(img, f'{confidence:.2f}', (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0),
                        2)
        return img


class VideoThread(QThread):
    update_video = pyqtSignal(QImage)

    def __init__(self, video_path, parent=None):
        super().__init__(parent)
        self.video_path = video_path
        self.running = True
        self.cap = cv2.VideoCapture(self.video_path)

        if not self.cap.isOpened():
            print(f"Error opening video file: {self.video_path}")
            return

        # 获取视频帧率
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.delay = 1000 / self.fps if self.fps > 0 else 33  # 每帧的延时（毫秒）

        # 创建定时器，定期更新视频帧
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(int(self.delay))  # Convert delay to integer

    def run(self):
        """启动线程时初始化定时器"""
        while self.running:
            time.sleep(0.1)  # 保持线程活跃

    def update_frame(self):
        """读取下一帧并发射信号更新界面"""
        ret, frame = self.cap.read()
        if not ret:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # 如果视频播放完毕，重新开始
            return
        # 转换 BGR 为 RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        height, width, channel = rgb_frame.shape
        bytes_per_line = 3 * width
        qimg = QImage(rgb_frame.data, width, height, bytes_per_line, QImage.Format_RGB888)
        self.update_video.emit(qimg.copy())  # 发射信号，更新界面

    def stop(self):
        """停止视频播放"""
        self.running = False
        self.timer.stop()
        self.cap.release()
        self.wait()


class MyWindow(QMainWindow, Ui_Form):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.inference = Inference(1, str(MODEL))
        self.is_inference_running = False
        self.ser = None
        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            print("无法打开摄像头，请检查摄像头连接。", file=sys.stderr)
            sys.exit(1)

        self.is_servos_moving = False
        self.last_action_time = time.time()

        self.servo_port = find_servo_port()
        if self.servo_port:
            print(f"Servo port found at: {self.servo_port}")
            self.ser = serial.Serial(self.servo_port, 115200, timeout=0.5)
        else:
            print("未找到串口设备，请检查 SORTER_PORT。", file=sys.stderr)
            sys.exit(1)

        time.sleep(1)

        self.serial_thread = SerialThread(self.ser)
        self.serial_thread.new_data.connect(self.update_text_browser)
        self.serial_thread.start()

        self.inference_thread = None

        self.video_thread = None
        video_path = APP_DIR / "video.mp4"
        if video_path.is_file():
            video = VideoThread(str(video_path))
            if video.cap.isOpened():
                self.video_thread = video
                video.update_video.connect(self.update_video_2)
                video.start()
        if self.video_thread is None:
            self.video_2.setText("未配置演示视频")

        # 绑定按钮点击事件到对应的功能函数
        self.kaishi.clicked.connect(self.start_inference)
        self.tingzhi.clicked.connect(self.stop)

    def start_inference(self):
        """开始推理"""
        if self.is_inference_running:
            return
        self.is_inference_running = True
        self.textBrowser.append("开始推理...")
        self.inference_thread = InferenceThread(self.cap, self.inference, self.serial_thread)
        self.inference_thread.update_ui.connect(self.update_text_browser)
        self.inference_thread.results_ready.connect(self.process_results)
        self.inference_thread.inference_done.connect(self.on_inference_done)
        self.inference_thread.update_frame_signal.connect(self.update_video_frame)  # 更新摄像头画面显示到video1
        self.inference_thread.start()

    def process_results(self, results):
        """处理推理结果"""
        for result in results:
            # 解包每个结果
            confidence, label, x1, y1, x2, y2 = result

            # 执行条件判断，确保 confidence 大于阈值，并且不在移动状态
            if confidence > 0.6 and not self.is_servos_moving:
                # 确保距离上次操作的时间大于6秒
                if time.time() - self.last_action_time > 6:
                    # 发送数据给串口
                    data_to_send = f"{confidence},{label}\n"
                    self.ser.write(data_to_send.encode('utf-8'))
                    self.is_servos_moving = True
                    self.last_action_time = time.time()
                break

    def on_inference_done(self):
        """推理完成后的处理，允许进行下一次推理"""
        self.is_servos_moving = False

    def update_text_browser(self, data):
        """更新 UI 中的 textBrowser 控件"""
        self.textBrowser.append(data)

    def update_video_frame(self, qimg):
        """更新 video1 显示摄像头捕获的图像"""
        pixmap = QPixmap.fromImage(qimg)
        self.video1.setPixmap(pixmap.scaled(self.video1.size(), Qt.KeepAspectRatio))

    def update_video_2(self, qimg):
        """更新 video_2 显示视频文件帧"""
        pixmap = QPixmap.fromImage(qimg)
        self.video_2.setPixmap(pixmap.scaled(self.video_2.size(), Qt.KeepAspectRatio))

    def on_fully_loaded(self):
        """接收到"Fully loaded"时，更新textBrowser并停止程序"""
        self.textBrowser.append("Fully loaded")
        self.stop()  # 停止程序

    def closeEvent(self, event):
        self.stop()
        event.accept()

    def stop(self):
        """退出前等待后台线程结束，再释放设备。"""
        if self.video_thread:
            self.video_thread.stop()
        if self.inference_thread:
            self.inference_thread.stop()
            self.inference_thread.wait()
        self.serial_thread.running = False
        self.serial_thread.wait()
        self.cap.release()
        self.ser.close()
        QApplication.quit()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())
