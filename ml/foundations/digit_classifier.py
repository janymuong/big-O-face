'''
Digit classifier: a feedforward net for flattened 28x28 images.
    Input(784) -> Linear(512) -> ReLU -> Dropout(0.2) -> Linear(10) -> Sigmoid


- Linear(784, 512): each hidden unit looks at every pixel.
- ReLU: the nonlinearity. Without it the two Linear layers would collapse
  into one.
- Dropout(0.2): during training, zeroes 20% of activations at random and
  scales the rest by 1 / 0.8 so the expected value is unchanged. It is a
  no-op in eval mode.
- Linear(512, 10) + Sigmoid: ten independent scores in (0, 1), one per digit.

Gotchas:
- The layers must be created in __init__ (so they register as parameters) and
  used in forward. Creating them inside forward would re-initialize them on
  every call.
- Define the modules in the same order as the architecture. Both layers draw
  from the seeded RNG during construction, so the order decides which random
  values each layer gets.
- Sigmoid gives independent per-class scores that don't sum to 1. Softmax
  would give a probability distribution.
- nn.Dropout only drops in train mode. A fresh nn.Module starts in train
  mode, so .eval() is for deterministic inference.
- Because forward re-seeds with torch.manual_seed(0) (as the starter code
  does), repeated calls in train mode use the same dropout mask. Normally you
  would not re-seed in forward.
- Linear needs float input. Pixel lists of ints are converted to float32.
- Pixels are used as given. Any scaling (for example dividing by 255) is the
  caller's job.
- Outputs are rounded to 4 decimals with torch.round(..., decimals=4).

Parameters: 784*512 + 512 + 512*10 + 10 = 407,050.

Complexity: O(B * (784*512 + 512*10)) time for batch size B.
'''

import torch
import torch.nn as nn


class Solution(nn.Module):
    def __init__(self):
        super().__init__()
        torch.manual_seed(0)
        self.fc1 = nn.Linear(784, 512)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        self.fc2 = nn.Linear(512, 10)
        self.sigmoid = nn.Sigmoid()

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        torch.manual_seed(0)
        x = torch.as_tensor(images, dtype=torch.float32)  # (B, 784)
        x = self.fc1(x)
        x = self.relu(x)
        x = self.dropout(x)
        x = self.fc2(x)
        x = self.sigmoid(x)
        return torch.round(x, decimals=4)