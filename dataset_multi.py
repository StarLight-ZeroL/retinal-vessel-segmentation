import os
import cv2
import numpy as np
import torch
from torch.utils.data import Dataset
from glob import glob

class MaplesDataset(Dataset):
    def __init__(self, images_path, masks_path, size=(512, 512)):
        self.images_path = images_path
        self.masks_path = masks_path
        self.size = size
        self.n_samples = len(images_path)

    def __getitem__(self, index):
        """ Reading image """
        image = cv2.imread(self.images_path[index], cv2.IMREAD_COLOR)
        image = cv2.resize(image, self.size)
        image = image / 255.0  # (512, 512, 3)
        image = np.transpose(image, (2, 0, 1))  # (3, 512, 512)
        image = image.astype(np.float32)
        image = torch.from_numpy(image)

        """ Reading mask """
        mask = cv2.imread(self.masks_path[index], cv2.IMREAD_GRAYSCALE)
        mask = cv2.resize(mask, self.size, interpolation=cv2.INTER_NEAREST)
        # mask 已经是 0-4 的类别标签了
        mask = mask.astype(np.int64)
        mask = torch.from_numpy(mask)

        return image, mask

    def __len__(self):
        return self.n_samples

def load_maples_data(root):
    images = sorted(glob(os.path.join(root, "images", "*.png")))
    masks = sorted(glob(os.path.join(root, "masks", "*.png")))
    return images, masks
