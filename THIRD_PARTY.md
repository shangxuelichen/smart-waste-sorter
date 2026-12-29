# 第三方说明

- 模型训练与导出基于 Ultralytics [YOLOv5 v7.0](https://github.com/ultralytics/yolov5/tree/v7.0)。随原工程提供的 GNU GPL 第 3 版许可文本保留在 [docs/YOLOv5-LICENSE.txt](docs/YOLOv5-LICENSE.txt)。上游源代码、训练说明及本项目的配置分别见上述链接与 [training/](training/README.md)。涉及上游代码、模型和衍生内容的使用及再分发须遵守其适用条款。
- 应用通过环境安装 NumPy、OpenCV、ONNX、ONNX Runtime、PyQt5 和 pySerial。固件依赖 Arduino 核心与 Servo 库。仓库不打包这些软件。分发包含依赖的程序时，请核对所用版本的许可，特别是 [PyQt5](https://www.riverbankcomputing.com/software/pyqt/intro) 的 GPL 或商业许可条件。
- 上述许可文本用于注明第三方来源。仓库未为作者原创部分另行指定许可证，也不改变第三方已适用的条款。
