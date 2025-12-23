import os

from tqdm import notebook as tqdm
import torch

import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
from torchvision.transforms import Resize
from torchvision.transforms import Compose
from torchvision.transforms import ToTensor
from torchvision.transforms import Normalize
from torchvision.transforms import RandomVerticalFlip
from torchvision.transforms import RandomHorizontalFlip

import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix

means = [0.3769291937351227, 0.4391755163669586, 0.3163606822490692] 
stds = [0.19574914872646332, 0.1959507316350937, 0.1705385148525238]
transform_train = Compose([RandomHorizontalFlip(), RandomVerticalFlip(), Resize(size=(64,64)), ToTensor(),Normalize(mean=means, std=stds)])
transform_val = Compose([Resize(size=(64,64)), ToTensor(),Normalize(mean=means, std=stds)])
transform_test = Compose([Resize(size=(64,64)), ToTensor(),Normalize(mean=means, std=stds)])

train_dataset = ImageFolder(root="/train",transform=transform_train)
val_dataset = ImageFolder(root="/val",transform=transform_val)
test_dataset = ImageFolder(root="/test",transform=transform_test)

import numpy as np
import matplotlib.pyplot as plt

def plot_conf_mat(C, labels, normalize=False, title="Confusion Matrix", cmap="Blues"):
    if normalize:
        C = C.astype(np.float64)
        row_sums = C.sum(axis=1, keepdims=True).clip(min=1e-12)
        C = C / row_sums

    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(C, interpolation='nearest', cmap=cmap)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    ax.set(
        xticks=np.arange(len(labels)),
        yticks=np.arange(len(labels)),
        xticklabels=labels,
        yticklabels=labels,
        xlabel="Predicted label",
        ylabel="True label",
        title=title if not normalize else f"{title} (normalized)"
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    fmt = ".2f" if normalize else "d"
    thresh = C.max() / 2.0 if C.size else 0
    for i in range(C.shape[0]):
        for j in range(C.shape[1]):
            ax.text(j, i, format(C[i, j], fmt),
                    ha="center", va="center",
                    color="white" if C[i, j] > thresh else "black")

    fig.tight_layout()
    return fig


def get_default_device():
    if torch.cuda.is_available():
        return torch.device('cuda')
    else:
        return torch.device('cpu')

def to_device(data, device):
    if isinstance(data, (list,tuple)):
        return [to_device(x, device) for x in data]
    return data.to(device, non_blocking=True)

class DeviceDataLoader():
    def __init__(self, dl, device):
        self.dl = dl
        self.device = device

    def __iter__(self):
        for b in self.dl:
            yield to_device(b, self.device)

    def __len__(self):
        return len(self.dl)

device = get_default_device()
device

class Bottleneck(nn.Module):
    expansion = 4
    def __init__(self, in_channels, out_channels, i_downsample=None, stride=1):
        super(Bottleneck, self).__init__()
        
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=1, stride=1, padding=0)
        self.batch_norm1 = nn.BatchNorm2d(out_channels)
        
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3, stride=stride, padding=1)
        self.batch_norm2 = nn.BatchNorm2d(out_channels)
        
        self.conv3 = nn.Conv2d(out_channels, out_channels*self.expansion, kernel_size=1, stride=1, padding=0)
        self.batch_norm3 = nn.BatchNorm2d(out_channels*self.expansion)
        
        self.i_downsample = i_downsample
        self.stride = stride
        self.relu = nn.ReLU()
        
    def forward(self, x):
        identity = x.clone()
        x = self.relu(self.batch_norm1(self.conv1(x)))
        
        x = self.relu(self.batch_norm2(self.conv2(x)))
        
        x = self.conv3(x)
        x = self.batch_norm3(x)
        
        if self.i_downsample is not None:
            identity = self.i_downsample(identity)
        x+=identity
        x=self.relu(x)
        
        return x

class Block(nn.Module):
    expansion = 1
    def __init__(self, in_channels, out_channels, i_downsample=None, stride=1):
        super(Block, self).__init__()
       
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, stride=stride, bias=False)
        self.batch_norm1 = nn.BatchNorm2d(out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1, stride=stride, bias=False)
        self.batch_norm2 = nn.BatchNorm2d(out_channels)

        self.i_downsample = i_downsample
        self.stride = stride
        self.relu = nn.ReLU()

    def forward(self, x):
      identity = x.clone()

      x = self.relu(self.batch_norm2(self.conv1(x)))
      x = self.batch_norm2(self.conv2(x))

      if self.i_downsample is not None:
          identity = self.i_downsample(identity)
      print(x.shape)
      print(identity.shape)
      x += identity
      x = self.relu(x)
      return x   
        
class ResNet(nn.Module):
    def __init__(self, ResBlock, layer_list, num_classes, num_channels=3):
        super(ResNet, self).__init__()
        self.in_channels = 64
        
        self.conv1 = nn.Conv2d(num_channels, 64, kernel_size=7, stride=2, padding=3, bias=False)
        self.batch_norm1 = nn.BatchNorm2d(64)
        self.relu = nn.ReLU()
        self.max_pool = nn.MaxPool2d(kernel_size = 3, stride=2, padding=1)
        
        self.layer1 = self._make_layer(ResBlock, layer_list[0], planes=64)
        self.layer2 = self._make_layer(ResBlock, layer_list[1], planes=128, stride=2)
        self.layer3 = self._make_layer(ResBlock, layer_list[2], planes=256, stride=2)
        self.layer4 = self._make_layer(ResBlock, layer_list[3], planes=512, stride=2)
        
        self.avgpool = nn.AdaptiveAvgPool2d((1,1))
        self.fc = nn.Linear(512*ResBlock.expansion, num_classes)
        
    def forward(self, x):
        x = self.relu(self.batch_norm1(self.conv1(x)))
        x = self.max_pool(x)

        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        
        x = self.avgpool(x)
        x = x.reshape(x.shape[0], -1)
        x = self.fc(x)
        
        return x
        
    def _make_layer(self, ResBlock, blocks, planes, stride=1):
        ii_downsample = None
        layers = []
        
        if stride != 1 or self.in_channels != planes*ResBlock.expansion:
            ii_downsample = nn.Sequential(
                nn.Conv2d(self.in_channels, planes*ResBlock.expansion, kernel_size=1, stride=stride),
                nn.BatchNorm2d(planes*ResBlock.expansion)
            )
            
        layers.append(ResBlock(self.in_channels, planes, i_downsample=ii_downsample, stride=stride))
        self.in_channels = planes*ResBlock.expansion
        
        for i in range(blocks-1):
            layers.append(ResBlock(self.in_channels, planes))
            
        return nn.Sequential(*layers)


def ResNet50(channels=3):
    return ResNet(Bottleneck, [3,4,6,3], 9, channels)


net = ResNet50()
net = net.to(device)
data = torch.randn(5,3,64,64)
data = data.to(device)
out = net(data)
assert(out.detach().cpu().numpy().shape == (5,9))
print("Forward pass successful, shape matches")

for layer in net.children():
  print(layer)
  print(sum(p.numel() for p in layer.parameters()))

from collections import Counter
from torch.utils.data import WeightedRandomSampler

targets = [y for _, y in train_dataset.samples]
counts = Counter(targets)
num_samples = len(targets)
class_weights = torch.tensor([num_samples / counts[i] for i in range(len(counts))], dtype=torch.float)
sample_weights = torch.tensor([class_weights[y] for y in targets], dtype=torch.float)
sampler = WeightedRandomSampler(sample_weights, num_samples, replacement=True)

train_dl = DataLoader(train_dataset, batch_size=64, sampler=sampler, shuffle=False)

val_dl = DataLoader(val_dataset, batch_size=64, shuffle=True)
test_dl = DataLoader(test_dataset, batch_size=16)

INITIAL_LR = 3e-4
MOMENTUM = 0.9
REG = 1e-3

criterion = nn.CrossEntropyLoss()
optimizer = optim.AdamW(net.parameters(), lr=INITIAL_LR, weight_decay=1e-4)

EPOCHS = 50
from torch.optim.lr_scheduler import LinearLR, CosineAnnealingLR, SequentialLR

warmup_epochs = 3
warmup = LinearLR(optimizer, start_factor=0.1, total_iters=warmup_epochs)
cosine = CosineAnnealingLR(optimizer, T_max=EPOCHS - warmup_epochs)
scheduler = SequentialLR(optimizer, schedulers=[warmup, cosine], milestones=[warmup_epochs])

CHECKPOINT_FOLDER = "./saved_model"

best_val_acc = 0
current_learning_rate = INITIAL_LR

DECAY_EPOCHS = 10
DECAY = 1

print("Training:")
print("="*50)

history = {'train_loss': [], 'train_acc': [], 'val_loss': [], 'val_acc': []}

for i in range(EPOCHS):
    net.train()
    print(f"Epoch {i}:")
    train_loss_sum = 0.0
    correct_examples = 0
    total_examples = 0

    for batch_idx, (inputs, targets) in tqdm.tqdm(enumerate(train_dl), desc="training...", total=len(train_dl)):
        inputs = inputs.to(device)
        targets = targets.to(device)

        optimizer.zero_grad()
        outputs = net(inputs)
        loss = criterion(outputs, targets)

        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        optimizer.step()

        bs = targets.size(0)
        train_loss_sum += loss.item() * bs
        _, predicted = torch.max(outputs, 1)
        correct_examples += (predicted == targets).sum().item()
        total_examples += bs

    avg_train_loss = train_loss_sum / max(1, total_examples)
    avg_train_acc  = correct_examples / max(1, total_examples)
    print(f"Training loss: {avg_train_loss:.4f}, Training accuracy: {avg_train_acc:.4f}")
    history['train_loss'].append(avg_train_loss)
    history['train_acc'].append(avg_train_acc)

    net.eval()
    val_loss_sum = 0.0
    val_correct = 0
    val_total = 0

    with torch.no_grad():
        for batch_idx, (inputs, targets) in tqdm.tqdm(enumerate(val_dl), desc="validating...", total=len(val_dl)):
            inputs = inputs.to(device)
            targets = targets.to(device)

            outputs = net(inputs)
            loss = criterion(outputs, targets)

            bs = targets.size(0)
            val_loss_sum += loss.item() * bs
            _, predicted = torch.max(outputs, 1)
            val_correct += (predicted == targets).sum().item()
            val_total += bs

    avg_val_loss = val_loss_sum / max(1, val_total)
    avg_val_acc  = val_correct / max(1, val_total)
    print(f"Validation loss: {avg_val_loss:.4f}, Validation accuracy: {avg_val_acc:.4f}")

    history['val_loss'].append(avg_val_loss)
    history['val_acc'].append(avg_val_acc)

    if avg_val_acc > best_val_acc:
        best_val_acc = avg_val_acc
        os.makedirs(CHECKPOINT_FOLDER, exist_ok=True)
        print("Saving ...")
        state = {
            'state_dict': net.state_dict(),
            'epoch': i,
            'lr': optimizer.param_groups[0]['lr'],
        }
        torch.save(state, os.path.join(CHECKPOINT_FOLDER, 'resnet50.pth'))

    print('')
    
    scheduler.step()

print("="*50)
print(f"Optimization finished: best validation accuracy is {best_val_acc:.4f}")

def plot_accuracies(history):
    accuracies = history['val_acc']
    plt.plot(accuracies, '-x')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.title("Accuracy Vs No. of Epochs")

def plot_losses(history):
    train_losses = history['train_loss']
    val_losses   = history['val_loss']
    plt.plot(train_losses, '-bx')
    plt.plot(val_losses, '-rx')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend(['Training','Validation'])
    plt.title("Loss Vs No. of Epochs")
    plt.yscale('log')

net.eval()

true_labels = []
predicted_labels = []

with torch.no_grad():
    for inputs, labels in tqdm.tqdm(test_dl, "evaluating..."):
        inputs = inputs.to(device)
        labels = labels.to(device)
        outputs = net(inputs)
        _, predicted = torch.max(outputs, 1)
        predicted_labels.extend(predicted.cpu().numpy())
        true_labels.extend(labels.cpu().numpy())

conf_mat = confusion_matrix(true_labels,predicted_labels)
class_names = train_dataset.classes
print(class_names)

fig1 = plot_conf_mat(conf_mat, class_names, normalize=False, title="Confusion Matrix (counts)")
plt.show()

fig2 = plot_conf_mat(conf_mat, class_names, normalize=True, title="Confusion Matrix")
plt.show()

plot_accuracies(history)
plot_losses(history)
