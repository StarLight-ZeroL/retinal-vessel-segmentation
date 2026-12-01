import os
import cv2
import numpy as np
from glob import glob
from tqdm import tqdm

def prepare_data():
    # 路径配置
    fundus_dir = os.path.join("data", "messidor")
    label_root = os.path.join("data", "MAPLES-DR", "train")
    save_root = os.path.join("data", "maples_combined")
    
    os.makedirs(os.path.join(save_root, "images"), exist_ok=True)
    os.makedirs(os.path.join(save_root, "masks"), exist_ok=True)

    # 获取所有原图
    fundus_files = glob(os.path.join(fundus_dir, "**", "*.tif"), recursive=True)
    fundus_map = {os.path.splitext(os.path.basename(f))[0]: f for f in fundus_files}
    
    # 标签分类定义
    # 优先级从低到高排列（高优先级的像素会覆盖低优先级的）
    # 0: Background
    # 1: Vessels
    # 2: OpticDisc
    # 3: Macula
    # 4: Lesions
    categories = {
        "Vessels": 1,
        "OpticDisc": 2,
        "Macula": 3,
        "Exudates": 4,
        "Hemorrhages": 4,
        "Microaneurysms": 4,
        "CottonWoolSpots": 4
    }

    # 以 Vessels 文件夹作为基准找到有标注的图片列表
    vessel_files = glob(os.path.join(label_root, "Vessels", "*.png"))
    print(f"开始处理，总共找到 {len(vessel_files)} 个带标签的样本...")

    match_count = 0
    for vf in tqdm(vessel_files):
        base_name = os.path.splitext(os.path.basename(vf))[0]
        
        # 寻找对应的原图
        if base_name not in fundus_map:
            # 尝试去掉可能有的 _PP 后缀匹配
            alt_name = base_name.replace("_PP", "")
            if alt_name in fundus_map:
                img_path = fundus_map[alt_name]
            else:
                continue
        else:
            img_path = fundus_map[base_name]

        match_count += 1
        
        # 读取原图
        img = cv2.imread(img_path)
        h, w = img.shape[:2]
        
        # 创建一个空的多分类 Mask (初始化为背景 0)
        combined_mask = np.zeros((h, w), dtype=np.uint8)
        
        # 遍历各分类，合成 Mask
        for cat_name, class_id in categories.items():
            cat_mask_path = os.path.join(label_root, cat_name, base_name + ".png")
            if os.path.exists(cat_mask_path):
                # 读入该类别的二值图
                m = cv2.imread(cat_mask_path, cv2.IMREAD_GRAYSCALE)
                # 将该类别所在区域填入对应的 class_id
                # 注意：这里我们使用 np.where 或直接赋值。高 id 覆盖低 id
                combined_mask[m > 0] = class_id
        
        # 统一缩放到 512x512 提高后续训练效率
        img_resized = cv2.resize(img, (512, 512))
        mask_resized = cv2.resize(combined_mask, (512, 512), interpolation=cv2.INTER_NEAREST)
        
        # 保存
        cv2.imwrite(os.path.join(save_root, "images", base_name + ".png"), img_resized)
        cv2.imwrite(os.path.join(save_root, "masks", base_name + ".png"), mask_resized)

    print(f"处理完成！成功匹配并生成了 {match_count} 组数据。")
    print(f"数据保存在: {save_root}")

if __name__ == "__main__":
    prepare_data()
