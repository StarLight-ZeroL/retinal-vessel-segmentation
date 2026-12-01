import os
import torch
from torch.utils.data import DataLoader
from model import build_unet
from dataset_multi import MaplesDataset, load_maples_data
from loss import MulticlassLoss
from tqdm import tqdm

# 开启性能优化标志
torch.backends.cudnn.benchmark = True

def train():
    # 1. 路径与配置
    data_root = os.path.join("data", "maples_combined")
    checkpoint_path = "files/multi_class_unet.pth"
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    epochs = 100
    batch_size = 16  # 已根据 4070 显存增加，如果运行依然顺畅可以尝试改为 24
    lr = 1e-4
    
    if not os.path.exists("files"):
        os.makedirs("files")

    # 2. 加载数据
    images, masks = load_maples_data(data_root)
    if not images or len(images) != len(masks):
        raise ValueError("Run python prepare_maples_data.py first to prepare paired MAPLES-DR samples.")
    print(f"Loaded {len(images)} samples for multi-class training.")
    
    dataset = MaplesDataset(images, masks, size=(512, 512))
    
    # 注意：在 Windows 上，如果 num_workers > 0 导致卡死，请将其改回 0
    train_loader = DataLoader(
        dataset, 
        batch_size=batch_size, 
        shuffle=True, 
        num_workers=0,      # 设为 0 彻底杜绝 Windows 多线程卡死问题
        pin_memory=True     # 开启内存锁定，加快数据传输
    )

    # 3. 初始化多分类模型和损失函数
    model = build_unet(out_channels=5).to(device)
    loss_fn = MulticlassLoss().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    # 4. 训练循环
    print(f"Starting Stable Training on 4070 (Batch Size: {batch_size})...")
    for epoch in range(epochs):
        model.train()
        epoch_loss = 0
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs}")
        for x, y in pbar:
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True) # (B, H, W)
            
            optimizer.zero_grad(set_to_none=True) # 稍微提速的置零方式
            y_pred = model(x) # (B, 5, H, W)
            
            loss = loss_fn(y_pred, y)
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
            pbar.set_postfix(loss=loss.item())

        avg_loss = epoch_loss / len(train_loader)
        print(f"Epoch {epoch+1} finished, Avg Loss: {avg_loss:.4f}")
        
        # 每 10 轮保存一次
        if (epoch + 1) % 10 == 0:
            torch.save(model.state_dict(), checkpoint_path)
            print(f"Saved checkpoint to {checkpoint_path}")

    print("Training Complete! Weight saved to: " + checkpoint_path)

if __name__ == "__main__":
    train()
