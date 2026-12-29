# 智能垃圾分拣桶

树莓派读取摄像头画面，用 ONNX Runtime 在 CPU 上检测四类垃圾。PyQt5 显示检测框、分数和分拣记录，Arduino 通过两路舵机驱动分拣机构。界面收到动作回执后才计数，计数只保留在本次运行中。

## 启动

准备带图形桌面的 64 位树莓派、OpenCV 可读取的摄像头（索引 0）、带 USB 串口的 Arduino 和两只舵机。先按[部署与排查](docs/deployment.md)核对接线、安装 Servo 库并准备固件。以下命令在仓库根目录执行，建议使用 Python 3.11。

```bash
sudo apt install python3-venv python3-pyqt5
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.projectbest3
```

默认串口为 `/dev/ttyACM0`。其他端口可用 `SORTER_PORT=/dev/ttyUSB0 python -m app.projectbest3`。启动需要相机和串口。点击“开始”后检测，点击“停止”退出。可选的 `app/video.mp4` 只用于第二块显示区域，仓库不提供视频，缺少它不影响识别。

## 接线和通信

树莓派通过 USB 连接 Arduino。舵机 1 信号接 D10，舵机 2 信号接 D9。按舵机规格选择独立电源，电源负极与 Arduino GND 共地。上电前核对机构行程，程序可能直接驱动至端点。

串口使用 115200 baud、8N1。主机发送一行 `分数,类别编号\n`，例如 `0.91,2.0\n`。固件把类别转为整数，分数大于 0.6 才动作。完成后先发 `Servo Done`，再发下表的英文类别，各占一行。

| 编号 | 类别 | 回执 | 舵机 1 | 舵机 2 |
| --- | --- | --- | --- | --- |
| 0 | 可回收物 | recyclable | 保持 0° | 180° → 90° |
| 1 | 有害垃圾 | hazardous | 60° → 0° | 180° → 90° |
| 2 | 厨余垃圾 | kitchen | 保持 0° | 0° → 90° |
| 3 | 其他垃圾 | other | 60° → 0° | 0° → 90° |

## 模型和限制

随附 `models/best20250320.onnx`（28,531,502 字节，opset 12，stride 32）。输入 `images` 为 RGB、float32、归一化到 0–1，直接缩放为 `1×3×640×640`。输出 `output0` 形状为 `1×25200×9`，每项包含中心坐标、宽高、目标分数和四个类别分数。

SHA-256 为 `046f3ad1e1cd09d64c1f835ec4d08c4cd4fd0ee4ab27d52301906ffe55ebfaba`。

- 按目标分数大于 0.65 初筛，选择类别分数最大项，再按类做 Soft-NMS。显示和发送的分数来自目标分数，可能经抑制衰减。
- 主机每次只发送首个符合条件的结果，距离初始化或上次发送须超过 6 秒。物体一直停留可能重复触发，未实现跟踪、回执重试或满载检测。
- 本地用 CPU 离线推理、模拟串口和无显示器 Qt 窗口验证过流程，固件按经典 Arduino Nano 编译通过。未做树莓派或实际机械联调，模型可能漏检或误判。

## 文件

| 路径 | 用途 |
| --- | --- |
| `app/` | 主程序、Qt Designer 界面及 Python 界面、Soft-NMS |
| `firmware/arduino/arduino.ino` | Arduino 双舵机固件 |
| `models/` | 单个推理模型 |
| [training/](training/README.md) | 数据布局与训练配置示例，不包含数据集 |
| [docs/](docs/deployment.md) | 环境、硬件调试与故障排查 |

第三方来源和使用条件见[第三方说明](THIRD_PARTY.md)。
