# 树莓派部署与排查

## 1. 先检查模型

在仓库根目录按 README 安装依赖并激活虚拟环境。Qt 使用系统提供的 PyQt5，OpenCV 使用 headless 版本，避免两套 Qt 插件相互影响。如系统的 Python 版本没有对应 ARM64 轮包，改用带 Python 3.11 的 64 位桌面环境。以下命令不会打开摄像头或串口。

```bash
sha256sum models/best20250320.onnx
python -m pip check
python -c "from app.projectbest3 import MODEL, Inference, np; m = Inference(1, str(MODEL)); print(m.infer(np.zeros((640, 640, 3), dtype=np.uint8)))"
```

将哈希与 README 对照。黑图返回空列表属于正常情况，若出现错误信息，先排查模型完整性和依赖。

## 2. 准备控制板

1. 在 Arduino IDE 中安装对应板卡核心和 Servo 库，打开 `firmware/arduino/arduino.ino`。选择实际板型与处理器。只做编译检查时，可用 `arduino-cli compile --fqbn arduino:avr:nano firmware/arduino` 验证经典 Nano 示例。
2. 先断开舵机供电，按实际板型上传。按 README 连接 D10、D9 与公共地，先脱开机械负载再验证方向和角度。舵机 1 在循环开始时回到 0°，舵机 2 的回中位置为 90°。
3. 在机构可自由运动时才进行动作测试。串口监视器设为 115200，行尾选换行，发送 `0.91,2.0` 将触发厨余动作。预期依次收到 `Servo Done` 和 `kitchen`。启动应用前关闭串口监视器。
4. 通过 USB 接入树莓派，在桌面终端检查 `ls -l /dev/serial/by-id/` 和 `ls -l /dev/video0`。设备编号变化时，可把稳定的串口符号链接赋给环境变量 `SORTER_PORT`。

## 3. 运行和排查

- 串口访问被拒绝时，使用 `id` 检查用户所在组和设备权限。若设备属于 dialout 且当前用户不在该组，可执行 `sudo usermod -aG dialout "$USER"`，重新登录后生效。
- 摄像头打不开时，检查索引 0、驱动及是否被其他程序占用。Qt 无法显示时请用本机图形桌面，检查是否存在旧环境遗留的 Qt 插件路径设置。
- 可从仓库根目录运行 `python -m app.projectbest3`，也可用脚本的绝对路径运行。窗口出现后点击“开始”，画面上方显示实时检测。首条指令受 6 秒间隔限制。
- 检测框出现但无计数时，检查阈值、串口速率和两行回执顺序。回执只表示固件结束了预定动作，不证明物体已落入正确仓位。
- 退出应用不会撤销已发送的动作。重新插拔设备后请重启程序。
