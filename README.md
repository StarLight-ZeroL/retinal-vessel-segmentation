# 视网膜血管分割系统

**Retinal Vessel Segmentation · 本科毕业设计**

把眼底彩照中的血管提取建模为像素级语义分割。项目用 PyTorch 训练和评估三种 U-Net 架构，再将验证阶段选出的模型权重接入 Flask API。用户在 Vue 页面中选择模型、上传一张或多张眼底图，即可查看原图与分割叠加图、比较结果并下载。

## 从数据到结果

~~~mermaid
flowchart LR
    A["DRIVE 眼底图与人工掩膜"] --> B["配对、划分、几何增强"]
    B --> C["PyTorch 训练与验证"]
    C --> D["单通道模型权重"]
    D --> E["独立测试集评估"]
    D --> F["Flask 加载模型"]
    G["Vue 上传图像并选择模型"] --> F
    F --> H["概率图、二值掩膜与图像指标"]
    H --> I["交互预览、下载与 SQLite 历史记录"]
~~~

### 1. 数据准备与训练

DRIVE 图像和人工标注按样本配对。先从官方训练集划出 20% 作验证，再对剩余训练样本的图像与掩膜同步做水平翻转、垂直翻转和旋转。官方测试集留给离线评估。图像统一到 512 × 512，掩膜以最近邻插值保留离散标签。

三种架构共享预处理、训练目标和权重格式，因而能在同一流程中比较模型选择对分割的影响。

| 模型 | 结构设计 |
| --- | --- |
| U-Net | 编码器提取多尺度特征，解码器上采样，并在同尺度拼接跳跃连接特征。 |
| Attention U-Net | 在跳跃连接上加入注意力门，用解码器特征对编码器特征进行空间加权。 |
| ResUNet | 在编码与解码阶段使用残差卷积块，并保留跨尺度的 U-Net 跳跃连接。 |

模型为每个像素输出一个 logit。训练使用 Adam，损失由 **BCEWithLogits 与 Dice loss** 相加。BCE 提供逐像素监督，Dice 直接衡量预测与人工血管区域的重叠，适合处理血管像素远少于背景像素的情况。训练脚本按验证损失保存最佳权重。离线评估从相同配置加载权重，在测试集上计算 IoU（Jaccard）、F1、召回率、精确率和像素准确率，同时导出原图、人工标注与预测结果的并排图。

### 2. 推理与后处理

前端传递选择的模型和图像，Flask 复用训练阶段的尺寸与归一化约定，将图像转换为 `1 × 3 × 512 × 512` 的输入张量。模型在评估模式下推理，通过 sigmoid 将 logit 转成血管概率，用 0.5 阈值生成掩膜，再以最近邻插值对齐上传图像的原始尺寸。

同一张掩膜同时用于生成血管图、原图叠加图和三联对比图，并计算血管像素占比、盒计数分形维数和基于距离变换的像素宽度估计。这些图像级描述量用于教学和结果探索。IoU、F1 等监督指标在有人工标注的离线测试阶段计算。

### 3. Web 交互与记录

Vue 3、Element Plus 与 Axios 负责单张或批量上传、模型切换、滑块对比和结果下载。Flask 提供推理与历史记录 API，使用 JWT 验证会话，SQLite 按用户保存结果路径与计算指标。训练、离线评估和推理服务通过 [模型注册表](model_registry.py) 共用架构与检查点路径。

## 并行实验 · MAPLES-DR 五分类

仓库另保留了一个眼底结构与病灶分割实验。数据脚本将 Messidor 原图与 MAPLES-DR 的独立标注掩膜对齐，把类别合成为 **背景、血管、视盘、黄斑与病灶**。五通道 U-Net 以加权交叉熵提供逐像素监督，并用加权 Tversky 损失对区域重叠、误检和漏检作不对称惩罚。这一实验有独立训练脚本与权重，Web 推理使用上面的单通道血管模型。

### 实际分割效果

![三种模型对同一张眼底图像的分割效果，依次展示原图、血管、疑似病灶、视盘和黄斑中心](docs/segmentation-comparison.png)

图中各行对应 U-Net、Attention U-Net 和 ResUNet。绿色标记血管，黄色标记疑似病灶，红色标记视盘，蓝色标记黄斑中心。同一输入下的并排结果便于观察细血管的连通性，以及各结构的位置和边界。

## 本地运行

使用 Python 3.12 和 Node.js。以下后端命令在仓库根目录运行。

~~~bash
python -m pip install -r requirements_backend.txt
python app.py
~~~

在另一个终端启动 Web 前端。

~~~bash
cd frontend
npm install
npm run serve
~~~

访问 [http://localhost:8080](http://localhost:8080)，首次使用时先注册。后端监听 `127.0.0.1:5000`。可通过 `JWT_SECRET_KEY` 指定持久化签名密钥，或在首次启动前用 `RETINA_ADMIN_PASSWORD` 设置管理员密码。

仓库提供源码。推理所需的单通道 `state_dict` 从训练生成，也可从可信来源取得后放到对应路径。启动时缺少权重的模型会返回未就绪状态。

| 模型选项 | 权重路径 |
| --- | --- |
| `unet` | `files/checkpoint.pth` |
| `attention_unet` | `files/attention_unet.pth` |
| `resunet` | `files/resunet.pth` |

### 复现 DRIVE 流程

从 [DRIVE](https://drive.grand-challenge.org/) 获取数据，在根目录的 `DRIVE/` 下保留 `training/` 与 `test/`，各自包含 `images/` 和 `1st_manual/`。

~~~bash
python dataset.py
python train_models.py --model unet
python test.py --model unet
~~~

将 `unet` 替换为 `attention_unet` 或 `resunet` 可训练和评估对应模型。结果图写入 `results/evaluation/<model>/`。五分类实验可将 Messidor 原图放入 `data/messidor/`，MAPLES-DR 标注放入 `data/MAPLES-DR/train/`，然后依次运行 `python prepare_maples_data.py` 和 `python train_multi_stable.py`。

## 代码导航

| 环节 | 入口 |
| --- | --- |
| DRIVE 配对、增强与张量加载 | [dataset.py](dataset.py) · [preprocess.py](preprocess.py) |
| 模型结构与训练目标 | [U-Net](model.py) · [Attention U-Net](model_attention_unet.py) · [ResUNet](model_resunet.py) · [loss.py](loss.py) |
| 训练、验证、离线评估 | [train_models.py](train_models.py) · [test.py](test.py) |
| 五分类数据准备与训练 | [prepare_maples_data.py](prepare_maples_data.py) · [dataset_multi.py](dataset_multi.py) · [train_multi_stable.py](train_multi_stable.py) |
| 推理服务和交互页面 | [app.py](app.py) · [frontend/](frontend/) |

本项目用于教学与研究演示。源码适用 [MIT License](LICENSE)。数据集的获取与使用遵循各自的授权条款。
