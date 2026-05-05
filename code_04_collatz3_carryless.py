# -*- coding: utf-8 -*-
"""code_04.ipynb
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


def get_valuation_and_sign(n):
    """Returns the 3-adic valuation v and the sign c (-1 or 1) based on NZT."""
    if n == 0:
        return 0, 1
    temp = n
    v = 0
    while temp % 3 == 0:
        temp //= 3
        v += 1
    t = temp % 3
    c = -1 if t == 1 else 1
    return v, c


# ---------------------------------------------------------
# Model B: Shiftless 3-adic (4n + c*3^v)  (carry ON, noise ON)
# ---------------------------------------------------------
def generate_shiftless_3adic_history(seed, steps):
    """Generates the Shiftless 3-adic trajectory using standard integer arithmetic."""
    n = seed
    history = []
    for _ in range(steps + 1):
        history.append(n)

        if n == 0:
            break

        v, c = get_valuation_and_sign(n)
        n = 4 * n + c * (3 ** v)
    return history

# ---------------------------------------------------------
# Model C: Carryless Shiftless 3-adic (GF(3)) 4n + c*3^v
# ---------------------------------------------------------
def generate_carryless_3adic_history(seed, steps):
    """
    Generates the Carryless Shiftless trajectory in GF(3).
    NZT noise is synchronized with the standard 3-adic Shiftless model.
    """
    n_shiftless = seed

    # Seed as base-3 polynomial (LSB at index 0)
    temp = seed
    trits = []
    if temp == 0:
        trits = [0]
    while temp > 0:
        trits.append(temp % 3)
        temp //= 3
    p = np.array(trits, dtype=np.int8)

    history = []

    for _ in range(steps + 1):
        # Convert polynomial back to integer for history tracking
        val = sum(int(coeff) * (3 ** i) for i, coeff in enumerate(p))
        history.append(val)

        if n_shiftless == 0:
            break

        # Extract NZT noise from the integer Shiftless trajectory
        v, c = get_valuation_and_sign(n_shiftless)

        # Polynomial multiplication: P(x) * (x+1) in GF(3)
        shifted = np.zeros(len(p) + 1, dtype=np.int8)
        shifted[1:] = p
        original = np.zeros(len(p) + 1, dtype=np.int8)
        original[:-1] = p
        p_next = (shifted + original) % 3

        # Inject NZT noise c * x^v into the GF(3) polynomial
        if v >= len(p_next):
            ext = np.zeros(v + 1, dtype=np.int8)
            ext[:len(p_next)] = p_next
            p_next = ext
        p_next[v] = (p_next[v] + c) % 3

        p = p_next

        # Update the integer Shiftless n_k for the next step's NZT extraction
        n_shiftless = 4 * n_shiftless + c * (3 ** v)

    return history

# ---------------------------------------------------------
# Main: Generate and Plot Comparison
# ---------------------------------------------------------
def plot_comparison(seed, steps):
    """Generates the matrices and exports the visual comparison to PNG."""
    hist_sft = generate_shiftless_3adic_history(seed, steps)
    hist_cl  = generate_carryless_3adic_history(seed, steps)

    max_val = max(max(hist_sft), max(hist_cl))
    width = ternary_length(max_val) + 2

    def build_matrix(history):
        mat = np.zeros((len(history), width), dtype=np.int8)
        for i, val in enumerate(history):
            mat[i] = to_trit_array(val, width)
        return mat

    mat_sft = build_matrix(hist_sft)
    mat_cl = build_matrix(hist_cl)

    fig, axes = plt.subplots(1, 2, figsize=(16, 10), facecolor="#0a0a0a")

    # 3-state Colormap for Ternary
    cmap = ListedColormap(["#0a0a0a", "#00FFCC", "#FF00FF"])

    titles = [
        "1. Shiftless 4n + c·3^v\n(Carry Avalanche + NZT Noise)",
        "2. Carryless 4n + c·3^v in GF(3)\n(NZT Noise Only)"
    ]
    mats = [mat_sft, mat_cl]

    tick_step = 50 if width > 100 else 10
    trit_labels = list(range(0, width, tick_step))
    x_positions = [width - 1 - t for t in trit_labels]

    for ax, mat, title in zip(axes, mats, titles):
        ax.imshow(mat, cmap=cmap, aspect="auto", interpolation="nearest")
        ax.set_title(title, color="white", fontsize=14, pad=15)

        ax.set_xticks(x_positions)
        ax.set_xticklabels(trit_labels)
        ax.set_xlabel("Trit Position (MSB ←  → LSB=0)", color="gray")
        ax.tick_params(colors="gray", labelsize=8)

        for spine in ax.spines.values():
            spine.set_color("#333333")

    axes[0].set_ylabel(f"Step k (3-adic Seed = {seed})", color="gray")

    plt.suptitle(
        f"The Anatomy of Chaos: 3-adic Seed {seed} (Steps: {steps})",
        color="white", fontsize=22, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])

    filename = f"shiftless_vs_carryless_3adic_seed_{seed}.png"
    plt.savefig(filename, dpi=300, facecolor="#0a0a0a", bbox_inches="tight")
    print(f"Success! Exported rendered plot to: {filename}")

    plt.show()


if __name__ == "__main__":
    for target_seed in [1, 28]:
        plot_comparison(seed=target_seed, steps=81)

