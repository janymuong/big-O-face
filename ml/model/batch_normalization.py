# ml/model/batch_normalization.py
'''
Batch normalization: normalize each feature across the batch (axis 0).

    training:  mu, var = batch mean / variance per feature
               running = (1 - m) * running + m * batch_stat
    inference: mu, var = running_mean, running_var
    x_hat = (x - mu) / sqrt(var + eps)
    out   = gamma * x_hat + beta

LayerNorm vs BatchNorm:
- LayerNorm normalizes across features within each sample (axis 1).
- BatchNorm normalizes across the batch for each feature (axis 0). At
  inference there may be no batch (one sample), so it uses the running
  averages collected during training instead.

Gotchas:
- Axis 0 for batch norm, axis 1 for layer norm. Mixing these up is the
  classic bug.
- In training, normalize with the BATCH stats. The running stats are updated
  from them, but never used for the current output.
- running_var update (here) uses the population variance, (0.9 * 1 + 0.1 * 32/3 = 1.9667). PyTorch's BatchNorm1d uses
  the unbiased variance (n/(n-1) larger) for the running_var update only,
  while still using the biased one to normalize. So running_var from
  nn.BatchNorm1d will differ from this one.
- Inference must not change the running stats.
- np.array(...) copies the running stats, so the caller's lists are never
  mutated.
- Batch size 1 in training gives var = 0, so the output collapses to beta.
  PyTorch raises an error for that case, while this version returns beta.
  
Complexity: O(B * F) time and space for batch size B and F features.
'''

from typing import List, Tuple

import numpy as np


class Solution:
    def batch_norm(
        self,
        x: List[List[float]],
        gamma: List[float],
        beta: List[float],
        running_mean: List[float],
        running_var: List[float],
        momentum: float = 0.1,
        eps: float = 1e-5,
        training: bool = True,
    ) -> Tuple[List[List[float]], List[float], List[float]]:
        x = np.asarray(x, dtype=np.float64)
        gamma = np.asarray(gamma, dtype=np.float64)
        beta = np.asarray(beta, dtype=np.float64)
        running_mean = np.array(running_mean, dtype=np.float64)  # copies
        running_var = np.array(running_var, dtype=np.float64)

        if training:
            mean = x.mean(axis=0)
            var = x.var(axis=0)  # population variance, per feature
            running_mean = (1 - momentum) * running_mean + momentum * mean
            running_var = (1 - momentum) * running_var + momentum * var
        else:
            mean, var = running_mean, running_var

        x_hat = (x - mean) / np.sqrt(var + eps)
        y = gamma * x_hat + beta

        return (
            np.round(y, 4).tolist(),
            np.round(running_mean, 4).tolist(),
            np.round(running_var, 4).tolist(),
        )