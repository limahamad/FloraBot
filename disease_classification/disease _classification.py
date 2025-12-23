import torch
from torchvision import transforms
from torch.utils.data import DataLoader
from PIL import Image
import matplotlib.pyplot as plt
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import os
from pathlib import Path

from lime import lime_image
from skimage.segmentation import mark_boundaries

PROJECT_ROOT = Path(__file__).resolve().parent

MODEL_PATH = PROJECT_ROOT / "saved_model/resnet50.pth"
INFER_DIR = PROJECT_ROOT / "data/test"
BATCH_SIZE = 16
NUM_CLASSES = 9
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

means = [0.3769291937351227, 0.4391755163669586, 0.3163606822490692]
stds = [0.19574914872646332, 0.1959507316350937, 0.1705385148525238]

infer_transform = transforms.Compose([
    transforms.Resize((64, 64)),
    transforms.ToTensor(),
    transforms.Normalize(mean=means, std=stds)
])

class Bottleneck(nn.Module):
    expansion = 4
    def __init__(self, in_channels, out_channels, i_downsample=None, stride=1):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=1)
        self.bn1 = nn.BatchNorm2d(out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3, stride=stride, padding=1)
        self.bn2 = nn.BatchNorm2d(out_channels)
        self.conv3 = nn.Conv2d(out_channels, out_channels*self.expansion, kernel_size=1)
        self.bn3 = nn.BatchNorm2d(out_channels*self.expansion)
        self.i_downsample = i_downsample
        self.relu = nn.ReLU()

    def forward(self, x):
        identity = x.clone()
        x = self.relu(self.bn1(self.conv1(x)))
        x = self.relu(self.bn2(self.conv2(x)))
        x = self.bn3(self.conv3(x))
        if self.i_downsample is not None:
            identity = self.i_downsample(identity)
        return self.relu(x + identity)

class ResNet(nn.Module):
    def __init__(self, block, layers, num_classes):
        super().__init__()
        self.in_channels = 64
        self.conv1 = nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3, bias=False)
        self.bn1 = nn.BatchNorm2d(64)
        self.relu = nn.ReLU()
        self.maxpool = nn.MaxPool2d(3, stride=2, padding=1)
        self.layer1 = self._make_layer(block, layers[0], 64)
        self.layer2 = self._make_layer(block, layers[1], 128, stride=2)
        self.layer3 = self._make_layer(block, layers[2], 256, stride=2)
        self.layer4 = self._make_layer(block, layers[3], 512, stride=2)
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        self.fc = nn.Linear(512 * block.expansion, num_classes)

    def _make_layer(self, block, blocks, planes, stride=1):
        downsample = None
        if stride != 1 or self.in_channels != planes * block.expansion:
            downsample = nn.Sequential(
                nn.Conv2d(self.in_channels, planes * block.expansion, kernel_size=1, stride=stride),
                nn.BatchNorm2d(planes * block.expansion),
            )
        layers = [block(self.in_channels, planes, downsample, stride)]
        self.in_channels = planes * block.expansion
        for _ in range(1, blocks):
            layers.append(block(self.in_channels, planes))
        return nn.Sequential(*layers)

    def forward(self, x):
        x = self.relu(self.bn1(self.conv1(x)))
        x = self.maxpool(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        x = self.avgpool(x)
        x = torch.flatten(x, 1)
        return self.fc(x)

def ResNet50():
    return ResNet(Bottleneck, [3, 4, 6, 3], NUM_CLASSES)

model = ResNet50()
checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
model.load_state_dict(checkpoint["state_dict"])
model.to(DEVICE)
model.eval()

class_names = ["1Bacterial", "2Early", "3Late", "4Mold", "5Septoria", "6Spider", "7target", "8Curl", "9Mosaic", "10"]

def batch_predict(images):
    tensors = []
    for img in images:
        pil = Image.fromarray(img.astype(np.uint8))
        tensors.append(infer_transform(pil))
    batch = torch.stack(tensors).to(DEVICE)
    with torch.no_grad():
        probs = F.softmax(model(batch), dim=1)
    return probs.cpu().numpy()

image_files = sorted([f for f in os.listdir(INFER_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg"))])
explainer = lime_image.LimeImageExplainer()

for fname in image_files:
    path = INFER_DIR / fname
    img = Image.open(path).convert("RGB")
    input_tensor = infer_transform(img).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        probs = F.softmax(model(input_tensor), dim=1)
        conf, pred = torch.max(probs, dim=1)

    print(f"{fname} -> Predicted: {class_names[pred.item()]}, Confidence: {conf.item():.2%}")

    img_np = np.array(img)
    explanation = explainer.explain_instance(
        img_np,
        batch_predict,
        top_labels=1,
        hide_color=0,
        num_samples=1000
    )

    label = explanation.top_labels[0]
    temp, mask = explanation.get_image_and_mask(
        label,
        positive_only=True,
        num_features=5,
        hide_rest=False
    )

    highlight = np.zeros_like(temp)
    highlight[mask == 1] = [144, 238, 144]
    alpha = 0.25
    blended = np.where(
        mask[..., None] == 1,
        (alpha * highlight + (1 - alpha) * temp).astype(np.uint8),
        temp
    )

    plt.imshow(mark_boundaries(blended / 255.0, mask))
    plt.axis("off")
    plt.show()
