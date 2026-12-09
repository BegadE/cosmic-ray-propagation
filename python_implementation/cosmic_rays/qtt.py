"""Binary quantization of TT vectors and MPO operators.

Bits run from most to least significant within x, then y, z, E. Grid sizes
must be powers of two; no padding or change of boundary conditions is used.
"""
import math
import torch
from . import tensor_train as tt


def split_core(core, local_size, count, tolerance):
    """TT-SVD within one coordinate, preserving its external TT bonds."""
    left, right = core.shape[0], core.shape[-1]
    work = core.reshape(left, local_size ** count, right)
    result = []
    for k in range(count - 1):
        matrix = work.reshape(left * local_size, -1)
        u, s, vh = torch.linalg.svd(matrix, full_matrices=False)
        rank = tt.retained_rank(s, tolerance / math.sqrt(max(1, count - 1)), len(s))
        result.append(u[:, :rank].reshape(left, local_size, rank))
        work = s[:rank, None] * vh[:rank]
        left = rank
    result.append(work.reshape(left, local_size, right))
    return result


def bits(n):
    if n < 2 or n & (n - 1):
        raise ValueError('QTT requires power-of-two mode sizes, at least two.')
    return n.bit_length() - 1


def vector(cores, tolerance=1e-11, max_rank=24):
    result = []
    for core in cores:
        result.extend(split_core(core, 2, bits(core.shape[1]), tolerance))
    return tt.rounded(result, tolerance, max_rank)


def operator(cores, tolerance=1e-13):
    result = []
    for core in cores:
        count = bits(core.shape[1])
        if core.shape[1] != core.shape[2]:
            raise ValueError('QTT operator modes must be square.')
        # Pair row/column bits before splitting into four-valued local indices.
        expanded = core.reshape(core.shape[0], *([2] * (2 * count)), core.shape[-1])
        order = [0] + [j for k in range(count) for j in (1+k, 1+count+k)] + [2*count+1]
        paired = expanded.permute(order).reshape(core.shape[0], 4 ** count, core.shape[-1])
        result.extend(g.reshape(g.shape[0], 2, 2, g.shape[-1])
                      for g in split_core(paired, 4, count, tolerance))
    return result
