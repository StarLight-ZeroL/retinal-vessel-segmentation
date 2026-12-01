from model import build_unet
from model_attention_unet import AttentionUNet
from model_resunet import ResUNet


MODEL_CONFIG = {
    "unet": (build_unet, "files/checkpoint.pth"),
    "attention_unet": (AttentionUNet, "files/attention_unet.pth"),
    "resunet": (ResUNet, "files/resunet.pth"),
}
