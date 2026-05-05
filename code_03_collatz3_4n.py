# -*- coding: utf-8 -*-
"""code_03.ipynb
"""

# Copyright (c) 2026 Hiroshi Harada
# Licensed under the MIT License.
# Date: May 5, 2026

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# ---------------------------------------------------------
# Utility: Convert integer to fixed-length trit array
# ---------------------------------------------------------
def to_trit_array(n, length):
    """Converts an integer to a right-aligned trit (base-3) array."""
    if n == 0:
        trits = [0]
    else:
        trits = []
        temp = n
        while temp > 0:
            trits.append(temp % 3)
            temp //= 3
        trits = trits[::-1]

    arr = np.zeros(length, dtype=np.int8)
    if len(trits) > 0:
        arr[-len(trits):] = trits
    return arr


def ternary_length(n):
    """Returns the exact number of base-3 digits of n."""
    if n == 0:
        return 1
    length = 0
    while n > 0:
        n //= 3
        length += 1
    return length

# ---------------------------------------------------------
# Model A: Standard 4n (With Carries)
# ---------------------------------------------------------
def generate_standard_4n_history(seed, steps):
    """
    Generates evolution of standard 4^k multiplication in Z:
        val_{k+1} = 4 * val_k
    """
    history = []
    val = seed
    for _ in range(steps + 1):
        history.append(val)
        val *= 4
    return history

# ---------------------------------------------------------
# Model B: Carryless 4n in GF(3)
# ---------------------------------------------------------
def generate_carryless_4n_history(seed, steps):
    """
    Generates evolution of (x+1)^k in GF(3):
        P_{k+1}(x) = (x+1)P_k(x)  (mod 3)
    This corresponds to carryless 4n in the ternary polynomial domain.
    """
    # Convert seed to base-3 trits (LSB at index 0)
    temp = seed
    trits = []
    if temp == 0:
        trits = [0]
    while temp > 0:
        trits.append(temp % 3)
        temp //= 3

    p_k = np.array(trits, dtype=np.int8)
    history = []

    for _ in range(steps + 1):
        # Convert polynomial back to integer for history tracking
        val = sum(int(c) * (3 ** i) for i, c in enumerate(p_k))
        history.append(val)

        # Polynomial multiplication by (x+1) over GF(3)
        shifted = np.zeros(len(p_k) + 1, dtype=np.int8)
        shifted[1:] = p_k

        original = np.zeros(len(p_k) + 1, dtype=np.int8)
        original[:-1] = p_k

        # Carryless addition in GF(3)
        p_next = (shifted + original) % 3
        p_k = p_next

    return history

# ---------------------------------------------------------
# Main Visualization and Export
# ---------------------------------------------------------
def export_4n_comparison(seed=1, steps=81):
    """
    Computes the evolution of:
        - Standard 4^k (with carries in Z)
        - Carryless (x+1)^k in GF(3)
    and exports a visual comparison to PNG.
    """
    hist_std = generate_standard_4n_history(seed, steps)
    hist_cl = generate_carryless_4n_history(seed, steps)

    max_val = max(max(hist_std), max(hist_cl))
    max_len = ternary_length(max_val) + 2  # margin for growth

    def build_mat(hist):
        mat = np.zeros((len(hist), max_len), dtype=np.int8)
        for i, val in enumerate(hist):
            mat[i, :] = to_trit_array(val, max_len)
        return mat

    mat_std = build_mat(hist_std)
    mat_cl = build_mat(hist_cl)

    fig, axes = plt.subplots(1, 2, figsize=(16, 10), facecolor="#0a0a0a")

    # 3-state Colormap for Ternary: Background(0), Trit(1), Trit(2)
    cmap = ListedColormap(["#0a0a0a", "#00FFCC", "#FF00FF"])

    axes[0].imshow(mat_std, cmap=cmap, aspect="auto", interpolation="nearest")
    axes[0].set_title(
        f"Standard 4ⁿ (With Carries)\nSeed = {seed}  →  4^k",
        color="white", fontsize=14, pad=15
    )

    axes[1].imshow(mat_cl, cmap=cmap, aspect="auto", interpolation="nearest")
    axes[1].set_title(
        f"Carryless 4ⁿ in GF(3)\nSeed = {seed}  →  (x+1)^k  (Ternary Gasket)",
        color="white", fontsize=14, pad=15
    )

    # X-axis tick settings (Right-aligned, LSB=0)
    tick_step = 50 if max_len > 100 else 10
    trit_labels = list(range(0, max_len, tick_step))
    x_positions = [max_len - 1 - t for t in trit_labels]

    for ax in axes:
        ax.set_xticks(x_positions)
        ax.set_xticklabels(trit_labels)
        ax.set_xlabel("Trit Position (MSB ←  → LSB=0)", color="gray")
        ax.tick_params(colors="gray", labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#333333")

    axes[0].set_ylabel("Step k", color="gray")

    plt.suptitle(
        "Standard 4ⁿ vs Carryless (x+1)ⁿ in GF(3):\n"
        "3-adic Carry Avalanche vs Pure Ternary Gasket",
        color="white", fontsize=20, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    png_filename = f"4n_3adic_seed_{seed}.png"
    plt.savefig(png_filename, dpi=300, facecolor="#0a0a0a", bbox_inches="tight")
    print(f"Success! Exported rendered plot to: {png_filename}")

    plt.show()


if __name__ == "__main__":
    # Recommended step counts for full ternary triangles: 1, 9, 27, 81, 243
    export_4n_comparison(seed=1, steps=81)

