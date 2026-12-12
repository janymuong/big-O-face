# ml/foundations/pytorch_basics.py
'''
PyTorch basics: reshape, column mean, concatenate, MSE loss.

    reshape:      t.reshape(-1, 2)           (M, N) -> (M*N/2, 2)
    average:      t.mean(dim=0)              reduces rows, one mean per column
    concatenate:  torch.cat((a, b), dim=1)   side by side, rows must match
    get_loss:     F.mse_loss(pred, target)   mean((pred - target)^2)

Gotchas:
- reshape reads elements in row-major order, so a (3, 4) of distinct values
  folds as [[a0, a1], [a2, a3], ...]. It does not transpose. Used: -1 for one
  dim and let torch infer it, or M*N // 2 explicitly.
- dim=0 means "collapse axis 0", so the result has one entry per column. It is
  not "average each row". Mixing this up is the classic bug.
- cat joins along an existing axis. dim=1 needs equal row counts (M), and the
  output is (M, N + M). torch.stack would add a new axis instead.
- mse_loss needs float tensors. Integer tensors raise an error.
- Round with torch.round(t, decimals=4). Python's round() does not work on
  multi-element tensors.
- mse_loss returns a 0-dim tensor. Use .item() when you want a Python float.

Complexity: all four are O(size of the tensors).
'''

import torch
import torch.nn.functional as F


class Solution:
    def reshape(self, to_reshape: torch.Tensor) -> torch.Tensor:
        # (M, N) -> (M*N/2, 2)
        out = torch.reshape(to_reshape, (to_reshape.numel() // 2, 2))
        return torch.round(out, decimals=4)

    def average(self, to_avg: torch.Tensor) -> torch.Tensor:
        # per-column mean
        return torch.round(torch.mean(to_avg, dim=0), decimals=4)

    def concatenate(self, cat_one: torch.Tensor, cat_two: torch.Tensor) -> torch.Tensor:
        # (M, N) and (M, M) -> (M, N + M)
        return torch.round(torch.cat((cat_one, cat_two), dim=1), decimals=4)

    def get_loss(self, prediction: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return torch.round(F.mse_loss(prediction, target), decimals=4)