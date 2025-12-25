# PCD Calibration 工程说明（中文）

## 概要

这是一个基于 PyQt6 + PyVista 的点云查看与切片分析工具，支持点云可视化、按高度切片、切片密度栅格化、基于密度的概率形态学处理以及图像级直线检测。适用于从三维点云中提取二维切片并做后处理（去噪、连通性增强、直线提取）场景。

## 目录与核心文件

- `main.py` / `main_window.py`：GUI 主入口和主窗口（交互、文件加载、切片控制、截图、调用直线检测）。
- `utils/point_cloud_handler.py`：点云加载（Open3D）、转为 PyVista `PolyData`、按高度切片函数 `slice_by_height`，以及后台加载线程 `LoadPointCloudThread`。
- `utils/slice_handler.py`：读取批量导出切片数据（`SliceDataReader`）、密度矩阵计算（`calculate_and_plot_density`）和渲染切片为图片的工具。
- `tools/slice_analyse.py`：切片分析主流程，包含 `probabilistic_morphology_op`（基于整体密度的概率形态学）和 `run_slice_analysis`。
- `tools/line_detect_beta.py`：图像级直线检测集合，提供 HoughP、LSD、RANSAC、轮廓拟合等方法及可配置的预处理流程。
- `utils/geometry_utils.py`：计算全局 XY 边界（`calculate_global_xy_bounds`）以及直线检测器抽象类。
- `utils/visualization.py`：在 `pyvistaqt.QtInteractor` 中显示点云并保存截图的封装。
- `tools/configs/`：包含示例配置文件，如 `morph_config.json`（概率形态学参数）。

## 依赖（建议安装）

在虚拟环境中安装：

```bash
pip install -r requirements.txt
```

主要依赖（摘录）：`PyQt6`, `pyvista`, `pyvistaqt`, `open3d`, `numpy`, `opencv-python`, `matplotlib`, `pandas`, `scikit-image`。部分功能（RANSAC 的 sklearn 实现）可选安装 `scikit-learn`。

## 快速运行

- 启动 GUI（交互式查看与切片）：

```bash
python -m pcd_calibration.main
```

- 运行切片分析脚本（对批量导出切片进行概率形态学处理）：

```bash
python tools/slice_analyse.py --pcd_file path/to/pcd --batch_base_dir path/to/batch_parent --slice_index 0 --config_file tools/configs/morph_config.json
```

- 运行批处理直线检测（示例脚本，需要提供配置文件）：

```bash
python tools/line_detect_beta.py --config path/to/config.json
```

注意：路径可按实际工作目录调整。

## 常用参数说明

- 切片（GUI）:
  - `height_ratio`：切片起始高度相对点云高度的比例（0.0 - 1.0），例如 0.5 表示中间高度。
  - `thickness_ratio`：切片厚度相对总高度的比例，值越大切片包含越多点。

- 密度栅格化（`slice_analyse.py`）：
  - `--resolution`：栅格分辨率（默认 1024，表示 1024x1024 网格）。分辨率越高，细节越多但计算越慢/占内存。

- 概率形态学配置（`morph_config.json`）中常见字段：
  - `type`：操作类型（`erode` 或 `dilate`）。
  - `rounds`：重复轮次数。
  - `kernel_size`：形态学核大小或自定义核。
  - `sensitivity`、`bias`：控制概率激活函数的形态（在 `probabilistic_morphology_op` 中用于 tanh 调整）。
  - `activation`：密度到概率映射的激活函数（例如 `x_cubed`）。

- 直线检测（`line_detect_beta.py`）常见参数：
  - 预处理：是否启用高斯模糊、中值模糊、Canny、形态学开/闭、骨架化等。
  - 算法选择：`HoughP` / `LSD` / `RANSAC` / `Contours`。
  - HoughP 参数：`rho`（像素分辨率），`theta_degrees`（角度步长），`threshold`，`min_line_length`，`max_line_gap`。

## 核心模块原理简介（面向非专业读者）

- 点云加载与切片：把点云读入内存（每点有 x,y,z），按 z 值筛选某个范围内的点，这样就得到“某个高度层”的点集合（类似切片）。
- 密度热力图：把所有点投影到平面，用网格统计每个小格子的点数，得到“哪里点多哪里点少”的热力图。
- 概率形态学：传统的膨胀/腐蚀是确定的，这里先根据整体密度把每个像素映射成一个概率（密度高的像素更可能被保留或扩展），再用随机化决定是否实际执行膨胀或腐蚀。优点是能在稀疏、不均匀的点云数据上更智能地去噪并保持真实结构。
- 直线检测：把处理后的切片当作普通图像，用成熟的图像算法（霍夫、LSD、RANSAC）找出明显的线段（例如墙边或台面边缘）。

## 使用建议与已知限制

- 对于非常大的点云，建议先在外部降采样或用较低 `--resolution` 进行密度计算以节省内存。
- 概率形态学含随机性，若需要可复现结果，请在脚本里固定随机种子（例如设置 `np.random.seed`）。
- 部分高级方法依赖额外库（如 `scikit-image`、`scikit-learn`），若缺失会回退到更基础的实现或打印警告。

## 示例工作流程（简介）

1. 在 GUI 中打开点云文件，观察整体 3D 形状。
2. 使用侧栏滑块选择想要分析的高度层并导出该切片（bitmap / pcd / density_matrix）。
3. 对导出的批次运行 `slice_analyse.py`，根据整体密度对切片做概率形态学处理并保存结果图。
4. 若需提取直线特征，运行 `line_detect_beta.py` 或在 GUI 的直线检测对话框中使用处理后图片进行检测。

## 我可以帮你做的下一步（可选）

- 生成一份精简的 PPT（或 Markdown 演示）用于向本科生讲解并演示；
- 写一个小脚本演示 `probabilistic_morphology_op` 在样例切片上的效果并输出中间图像；
- 或帮助你在本机创建并激活 Python 虚拟环境、安装依赖并运行 GUI（需要允许运行命令）。

---

文件位置: 本 README 已添加到仓库：`code/pcd_calibration/README.md`
