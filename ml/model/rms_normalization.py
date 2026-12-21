'''
RMS normalization: scale by the root mean square, no mean subtraction, no beta.

    rms   = sqrt(mean(x^2) + eps)
    x_hat = x / rms
    out   = gamma * x_hat

compared with LayerNorm:
- LayerNorm re-centers (subtract mean) AND re-scales (divide by std), then
  applies gamma and beta.
- RMSNorm only re-scales, by the RMS. No centering, no beta. Fewer
  parameters, less compute, and it works about as well 
  in practice, Llama, Mistral and others use it.
- If the mean of x is already 0, RMS equals the std and the two give the same
  normalized values.

Gotchas:
- mean(x^2), NOT var(x). the mean is never subtracted, so RMS is
  sqrt(mean of squares), not the standard deviation.
- eps goes inside the square root: sqrt(mean(x^2) + eps).
- the output keeps the sign and offset of x. a constant positive input stays
  positive (x / rms ~ 1), where LayerNorm would map it to 0.
- all-zero input gives 0 / sqrt(eps) = 0, not nan, because of eps.
- only gamma, with the same length as x.
- return a plain list.

complexity: O(n) time and space for n features.
'''
from typing import List
import numpy as np


class Solution:
    def rms_norm(self, x: List[float], gamma: List[float], eps: float = 1e-5) -> List[float]:
        x = np.asarray(x, dtype=np.float64)
        gamma = np.asarray(gamma, dtype=np.float64)

        rms = np.sqrt(np.mean(x ** 2) + eps)
        return np.round(gamma * (x / rms), 4).tolist()