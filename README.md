# A single-size GCD matrix criterion for the Riemann hypothesis

**Robin Gounder** (Vaionex Corporation) and **Samuel Schmidt** (Vaionex Corporation and Cornell University)  
Research preprint · 1 January 2027 · [v1.0.2](https://github.com/Kohze/single-size-gcd-matrix-criterion/releases/tag/v1.0.2) · [Correspondence](mailto:robin@vaionex.com)

[Read the PDF](https://github.com/Kohze/single-size-gcd-matrix-criterion/releases/download/v1.0.2/A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis.pdf) · [LaTeX](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis.tex) · [BibTeX](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis.bib) · [Download all files](https://github.com/Kohze/single-size-gcd-matrix-criterion/releases/download/v1.0.2/A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis-source.zip)

We give an eventual inequality equivalent to the Riemann hypothesis using a prescribed finite GCD matrix and a benchmark defined by real integrals. A prescribed Rayleigh quotient on a single divisor set also suffices.

The equivalence is a criterion for the Riemann hypothesis. Its eventual sign is unresolved. The finite check at size 2^112 illustrates why a single reversal does not decide the asymptotic assertion.

## Formal checks

The modules check bounds for sampling, compression, sign transfer and the algebra of the finite certificate. Interval arithmetic and integer comparisons also run outside Lean. The zero formulas and equivalences remain written proofs.

[Grid.lean](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/lean/Grid.lean) (7) · [Certificate.lean](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/lean/Certificate.lean) (4)

The 11 [axiom reports](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/evidence/lean.txt) concern selected declarations. The [kernel log](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/evidence/kernel.txt) records the replay of all 2 modules by Lean with Mathlib as an imported dependency. The principal theorems rely on the written proofs.

## Reproduce the checks

Extract the [source archive](https://github.com/Kohze/single-size-gcd-matrix-criterion/releases/download/v1.0.2/A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis-source.zip) and run the [manifest check](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/verify.py) in its top-level directory before rebuilding. This checks the distributed bytes and recorded reports.

```sh
python -B verify.py
```

Use a working copy for the remaining commands. They regenerate [evidence files](https://github.com/Kohze/single-size-gcd-matrix-criterion/tree/v1.0.2/evidence) or the PDF. Timestamps, line endings and floating-point results may vary. Use Python 3.11 with assertions enabled and the versions listed in [requirements.txt](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/requirements.txt).

```sh
python -m pip install -r requirements.txt
python -B checks/criterion.py
python -B checks/certificate.py
```

For the [Lean replay](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/checks/lean.py) use Git, Lean 4.34.1 through elan and a built [Mathlib checkout](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612) with dependencies under `.lake/packages`. Replace the last argument below with the checkout directory. The script checks the revision, treats warnings as errors, checks the axiom lists and runs leanchecker.

```sh
python -B checks/lean.py --mathlib PATH_TO_BUILT_MATHLIB
```

## Build the paper

Use pdfLaTeX with the packages listed in the [preamble](https://github.com/Kohze/single-size-gcd-matrix-criterion/blob/v1.0.2/A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis.tex). Keep the evidence directory alongside the source and run the command three times for cross-references.

```sh
pdflatex -interaction=nonstopmode -halt-on-error A-Single-Size-GCD-Matrix-Criterion-for-the-Riemann-Hypothesis.tex
```

## Generative AI disclosure

OpenAI Codex contributed substantially to the mathematical development, proof checking, literature search, exposition, Lean files and numerical tests. This preprint awaits independent mathematical and author review.

## Publication history

The [original public release](https://github.com/Kohze/single-size-gcd-matrix-criterion/releases/tag/v1.0.0) appeared on 30 December 2026. This revision explains conditional consequences of [OpenAI’s Paper VII](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/VII/paper.tex), added to GitHub on 31 December 2026. The proofs of the matrix criteria remain independent of those claims.
