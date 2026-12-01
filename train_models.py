import argparse
import time
from glob import glob

import torch
from torch.utils.data import DataLoader

from preprocess import DriveDataset
from loss import DiceBCELoss
from utils import seeding, create_dir, epoch_time

from model_registry import MODEL_CONFIG

def train_one_epoch(model, loader, optimizer, loss_fn, device):
    epoch_loss = 0.0
    model.train()
    for x, y in loader:
        x = x.to(device, dtype=torch.float32)
        y = y.to(device, dtype=torch.float32)

        optimizer.zero_grad()
        y_pred = model(x)
        loss = loss_fn(y_pred, y)
        loss.backward()
        optimizer.step()
        epoch_loss += loss.item()

    return epoch_loss / len(loader)

def evaluate_one_epoch(model, loader, loss_fn, device):
    epoch_loss = 0.0
    model.eval()
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device, dtype=torch.float32)
            y = y.to(device, dtype=torch.float32)

            y_pred = model(x)
            loss = loss_fn(y_pred, y)
            epoch_loss += loss.item()

    return epoch_loss / len(loader)

def run_training(model_name, train_loader, valid_loader, device, num_epochs=70, lr=1e-4):
    print(f"\n{'='*50}\n开始训练模型: {model_name}\n{'='*50}")
    
    model_class, checkpoint_path = MODEL_CONFIG[model_name]
    model = model_class(out_channels=1).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = DiceBCELoss()
    
    best_valid_loss = float("inf")

    for epoch in range(num_epochs):
        start_time = time.time()

        train_loss = train_one_epoch(model, train_loader, optimizer, loss_fn, device)
        valid_loss = evaluate_one_epoch(model, valid_loader, loss_fn, device)
        
        end_time = time.time()
        epoch_mins, epoch_secs = epoch_time(start_time, end_time)

        if valid_loss < best_valid_loss:
            print(f"[{model_name}] Epoch {epoch+1:02} - 验证损失从 {best_valid_loss:2.4f} 降至 {valid_loss:2.4f}。保存权重至 {checkpoint_path}")
            best_valid_loss = valid_loss
            torch.save(model.state_dict(), checkpoint_path)
        else:
            print(f"[{model_name}] Epoch {epoch+1:02} ({epoch_mins}m {epoch_secs}s) - Train Loss: {train_loss:.4f} | Valid Loss: {valid_loss:.4f}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train a binary vessel segmentation model on DRIVE.")
    parser.add_argument("--model", choices=MODEL_CONFIG, default="unet")
    parser.add_argument("--epochs", type=int, default=70)
    parser.add_argument("--batch-size", type=int, default=2)
    args = parser.parse_args()

    seeding(42)
    create_dir("files")

    train_x = sorted(glob("data/train/image/*"))
    train_y = sorted(glob("data/train/mask/*"))
    valid_x = sorted(glob("data/val/image/*"))
    valid_y = sorted(glob("data/val/mask/*"))

    if not train_x or not valid_x or len(train_x) != len(train_y) or len(valid_x) != len(valid_y):
        parser.error("Run python dataset.py first to prepare paired DRIVE training and validation samples.")
    if args.epochs < 1 or args.batch_size < 1:
        parser.error("Epochs and batch size must be positive.")

    print(f"数据集已加载 - 训练集: {len(train_x)} | 验证集: {len(valid_x)}")

    train_dataset = DriveDataset(train_x, train_y)
    valid_dataset = DriveDataset(valid_x, valid_y)

    train_loader = DataLoader(dataset=train_dataset, batch_size=args.batch_size, shuffle=True)
    valid_loader = DataLoader(dataset=valid_dataset, batch_size=args.batch_size, shuffle=False)

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用计算设备: {device}")

    run_training(args.model, train_loader, valid_loader, device, args.epochs)
