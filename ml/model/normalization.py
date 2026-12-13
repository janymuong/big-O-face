"""
Normalization layers. Currently: layer normalization.

Layer norm: normalize one sample across its features.

    mu     = mean(x)
    var    = mean((x - mu)^2)              (population variance, ddof=0)
    x_hat  = (x - mu) / sqrt(var + eps)
    out    = gamma * x_hat + beta

Why it exists: activations can drift in scale from layer to layer. LayerNorm
re-centers (mean 0) and re-scales (variance ~1) each sample's features, then
gamma and beta let the network learn whatever scale and shift it actually
wants. Every transformer block uses it twice.

LayerNorm vs BatchNorm:
- LayerNorm computes statistics over the features of ONE sample, so it does
  not depend on batch size and behaves the same in training and inference.
- BatchNorm computes statistics over the batch for each feature, which needs
  running averages at inference time.

Gotchas:
- Variance is the population variance (divide by n). np.var does this by
  default. torch.var defaults to the unbiased version (n-1), which would give
  different numbers, while nn.LayerNorm itself uses the biased one.
- eps goes inside the square root: sqrt(var + eps), not sqrt(var) + eps.
- Constant input has var = 0, so x_hat = 0 and out = beta. Without eps this
  would be 0 / 0 = nan.
- Gamma and beta have the same length as x: one scale and one shift per
  feature.
- Round once at the end.

Complexity: O(n) time and space for n features.
"""

import numpy as np
from numpy.typing import NDArray


class Solution:
    def forward(
        self,
        x: NDArray[np.float64],
        gamma: NDArray[np.float64],
        beta: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        x = np.asarray(x, dtype=np.float64)
        gamma = np.asarray(gamma, dtype=np.float64)
        beta = np.asarray(beta, dtype=np.float64)
        eps = 1e-5

        mean = np.mean(x)
        var = np.var(x)  # population variance
        x_hat = (x - mean) / np.sqrt(var + eps)

        return np.round(gamma * x_hat + beta, 5)