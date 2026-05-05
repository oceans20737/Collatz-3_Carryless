# -*- coding: utf-8 -*-
"""code_01.ipynb
"""

# Copyright (c) 2026 Hiroshi Harada
# Licensed under the MIT License.
# Date: May 5, 2026

import numpy as np
import matplotlib.pyplot as plt
import csv

# ---------------------------------------------------------
# Utility: 3-adic specific functions
# ---------------------------------------------------------
def get_non_3_part(n):
    """Remove all factors of 3 from n."""
    if n == 0:
        return 0
    while n % 3 == 0:
        n //= 3
    return n

def is_power_of_3(n):
    """Check if n is an exact power of 3."""
    if n <= 0:
        return False
    while n % 3 == 0:
        n //= 3
    return n == 1

# ---------------------------------------------------------
# Model A: Standard Collatz-3 (Non-3 multiples only)
# ---------------------------------------------------------
def generate_standard_3adic_history(seed, steps):
    """
    Generates the standard Collatz-3 trajectory (non-3-multiples only).
    n_{k+1} = (4n ± 1) / 3, followed by removing all factors of 3.
    """
    n = get_non_3_part(seed)
    history = []

    for _ in range(steps + 1):
        history.append(n)

        # Fixed point at 1 (non-3 part)
        if n == 1:
            # Keep 1 as a fixed point
            continue

        # Collatz-3 update on non-3 multiples
        if n % 3 == 1:
            n = (4 * n - 1) // 3
        elif n % 3 == 2:
            n = (4 * n + 1) // 3

        # Remove all 3-factors again
        n = get_non_3_part(n)

    return history

# ---------------------------------------------------------
# Model B: Shiftless 3-adic Collatz (4n + c * 3^v)
# ---------------------------------------------------------
def generate_shiftless_3adic_history(seed, steps):
    """
    Generates the Shiftless Collatz-3 trajectory, retaining NZT weight:
        n_{k+1} = 4n_k + c_k * 3^{v_k}
    Stops when a 3-power (Jackpot) is reached.
    """
    n = seed
    history = []

    for _ in range(steps + 1):
        history.append(n)

        # Jackpot: exact power of 3 → stop evolution
        if is_power_of_3(n):
            break

        # Extract 3-adic valuation v and non-3 part
        temp = n
        v = 0
        while temp % 3 == 0:
            temp //= 3
            v += 1

        t = temp % 3
        c = -1 if t == 1 else 1  # choose sign to zero out NZT
        n = 4 * n + c * (3 ** v)

    return history

# ---------------------------------------------------------
# Utility: Export Verification Results (CSV & High-Res PNG)
# ---------------------------------------------------------
def export_verification_results(seed, steps):
    """
    Computes the equivalence:
        Standard Collatz-3 (non-3 part)
        vs
        Shiftless Collatz-3 normalized by removing 3-factors
    and exports the results to CSV and PNG.
    """
    hist_std = generate_standard_3adic_history(seed, steps)
    hist_sft = generate_shiftless_3adic_history(seed, steps)

    # Align lengths (in case Shiftless stops early at Jackpot)
    max_len = min(len(hist_std), len(hist_sft), steps + 1)

    cell_text = []
    for k in range(max_len):
        std_n = hist_std[k]
        sft_n = hist_sft[k]

        # Normalize Shiftless N by removing its 3-factors
        sft_non3 = get_non_3_part(sft_n)

        # Verify strict mathematical equivalence
        status = "MATCH" if std_n == sft_non3 else "FAIL"

        cell_text.append([str(k), str(std_n), str(sft_n), str(sft_non3), status])

    col_labels = ["Step k", "Standard Collatz-3", "Shiftless (N)", "Non-3 Part (N)", "Status"]

    # --- 3. Export to CSV ---
    csv_filename = f"equivalence_shiftless_3adic_seed_{seed}.csv"
    with open(csv_filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(col_labels)
        writer.writerows(cell_text)
    print(f"Success! Exported numerical data to: {csv_filename}")

    # --- 4. Export to High-Res PNG (Table Visualization) ---
    fig_height = max(6, max_len * 0.3)
    fig, ax = plt.subplots(figsize=(12, fig_height), dpi=300)
    ax.axis("tight")
    ax.axis("off")

    table = ax.table(cellText=cell_text, colLabels=col_labels,
                     loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.5)

    # Header styling
    for j in range(len(col_labels)):
        table[0, j].set_text_props(weight="bold", color="white")
        table[0, j].set_facecolor("#333333")

    # Data rows styling
    for i in range(1, max_len + 1):
        for j in range(len(col_labels)):
            if i % 2 == 0:
                table[i, j].set_facecolor("#f9f9f9")

            # Highlight Jackpot state (Power of 3) in the Shiftless model
            sft_val = int(cell_text[i - 1][2])
            if j == 2 and is_power_of_3(sft_val) and i - 1 > 0:
                table[i, j].set_facecolor("#e0f7fa")
                table[i, j].set_text_props(weight="bold", color="#006064")

    plt.suptitle(
        f"Numerical Equivalence Verification (3-adic Seed: {seed})",
        fontweight="bold", fontsize=16, y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    png_filename = f"equivalence_shiftless_3adic_seed_{seed}.png"
    plt.savefig(png_filename, bbox_inches="tight", facecolor="white")
    print(f"Success! Exported rendered table to: {png_filename}")
    plt.close()

# ---------------------------------------------------------
# Main Execution
# ---------------------------------------------------------
def main(seed=8, steps=25):
    print("Initiating 3-adic equivalence verification and exporting artifacts...")
    export_verification_results(seed, steps)

if __name__ == "__main__":
    main(seed=28, steps=25)

