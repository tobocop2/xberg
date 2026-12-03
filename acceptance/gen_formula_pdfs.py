"""Generate the formula PDFs and the oracle: the LaTeX source each PDF was rendered from.

The oracle is the generator's own source string, not xberg output. A PDF counts as
"recognised" when the output holds one of the LaTeX commands in `keys` for that input.
"""
import json
import sys

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402

CASES = {
    "f1": (r"\int_{0}^{\infty} e^{-x^{2}}\,dx=\frac{\sqrt{\pi}}{2}", ["\\int", "\\frac", "\\sqrt"]),
    "f2": (r"\sum_{n=1}^{\infty}\frac{1}{n^{2}}=\frac{\pi^{2}}{6}", ["\\sum", "\\frac"]),
    "f3": (r"E=mc^{2},\quad \nabla\cdot\mathbf{E}=\frac{\rho}{\epsilon_{0}}", ["\\frac", "\\nabla", "^"]),
}

PARA = (
    "Consider the following identity, which we use in the remainder of this note.",
    "The identity above holds for every real number in the stated range and is used again below.",
)


def render(name, latex, out_dir):
    fig = plt.figure(figsize=(8.5, 11))
    fig.text(0.1, 0.90, PARA[0], fontsize=13)
    fig.text(0.1, 0.87, "We state it once and then apply it to the examples that follow.", fontsize=13)
    fig.text(0.5, 0.70, f"${latex}$", fontsize=30, ha="center", va="center")
    fig.text(0.1, 0.50, PARA[1], fontsize=13)
    fig.text(0.1, 0.47, "Nothing else on this page depends on the formula.", fontsize=13)
    fig.savefig(f"{out_dir}/{name}.pdf")
    plt.close(fig)


def main(out_dir):
    oracle = {}
    for name, (latex, keys) in CASES.items():
        render(name, latex, out_dir)
        oracle[name] = {"latex": latex, "keys": keys}
    with open(f"{out_dir}/oracle.json", "w") as handle:
        json.dump(oracle, handle, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
