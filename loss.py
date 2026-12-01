import torch
import torch.nn as nn
import torch.nn.functional as F


class DiceBCELoss(nn.Module):
    """Combine pixel-wise logit supervision with foreground overlap."""

    def forward(self, logits, targets):
        probabilities = torch.sigmoid(logits).flatten(1)
        foreground = targets.flatten(1)
        intersection = (probabilities * foreground).sum(dim=1)
        dice = (2 * intersection + 1e-6) / (
            probabilities.sum(dim=1) + foreground.sum(dim=1) + 1e-6
        )
        return F.binary_cross_entropy_with_logits(logits, targets) + 1 - dice.mean()


class MulticlassLoss(nn.Module):
    """
    终极抗噪且保留细节的损失函数
    显著提升背景惩罚，抑制碎屑噪点
    """
    def __init__(self):
        super(MulticlassLoss, self).__init__()
        # 进一步平衡权重：背景设为 2.0 (强力压制噪点), 血管(1.5), 视盘(3.0), 黄斑(10.0), 病灶(8.0)
        self.weights = torch.tensor([2.0, 1.5, 3.0, 10.0, 8.0])

    def forward(self, inputs, targets):
        device = inputs.device
        weights = self.weights.to(device)
        
        # 1. 基础分类损失
        ce_loss = F.cross_entropy(inputs, targets.long(), weight=weights)
        
        # 2. 预测概率
        inputs_soft = F.softmax(inputs, dim=1)
        targets_one_hot = F.one_hot(targets.long(), 5).permute(0, 3, 1, 2).float()
        
        # 3. Tversky 损失：极高 alpha (1.5) 专门针对 FP (噪点) 执行惩罚
        alpha = 1.5 # 严厉惩罚噪点
        beta = 0.5  # 适度惩罚漏报
        
        tp = torch.sum(inputs_soft * targets_one_hot, dim=(0, 2, 3))
        fp = torch.sum(inputs_soft * (1 - targets_one_hot), dim=(0, 2, 3))
        fn = torch.sum((1 - inputs_soft) * targets_one_hot, dim=(0, 2, 3))
        
        tversky = (tp + 1e-6) / (tp + alpha * fp + beta * fn + 1e-6)
        loss_tversky = 1 - (torch.sum(tversky * weights) / torch.sum(weights))
        
        return ce_loss + loss_tversky
