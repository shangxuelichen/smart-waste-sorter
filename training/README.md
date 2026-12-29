# 训练参考

训练使用独立的 [YOLOv5 v7.0](https://github.com/ultralytics/yolov5/tree/v7.0) 环境。项目只提供整理后的四类配置和导出的 ONNX，未分发训练数据、预训练权重或训练日志。

1. 按上游说明准备训练依赖。在 YOLOv5 仓库的同级目录建立 `datasets/waste/`，其下分别建立 `train`、`val`、`test`，每个子目录内放置 `images/` 和 `labels/`。
2. 自行准备可使用的图像和同名 TXT 标注。每行格式为 `class_id x_center y_center width height`，坐标和宽高归一化到 0–1。保持 [yolo.yaml](yolo.yaml) 的编号顺序。
3. 将配置复制到上游仓库 `data/yolo.yaml`，在上游根目录准备好 `yolov5s.pt` 后执行示例命令。

```bash
python train.py --data data/yolo.yaml --cfg models/yolov5s.yaml --weights yolov5s.pt --img 640 --batch-size 8 --epochs 600 --optimizer SGD
python export.py --weights runs/train/exp/weights/best.pt --include onnx --imgsz 640 --opset 12
```

将导出命令的权重路径替换为实际训练输出。参数取自同目录的训练记录，其中 600 是轮数上限。旧说明提到的 YOLOv5n 与记录中的 YOLOv5s 不一致，示例按记录编写。缺少原始数据和完整训练环境，不能保证重新得到相同权重。替换部署模型前须核对输入、输出和类别顺序。
