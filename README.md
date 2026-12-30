# The circuit complexity of a precursor is twice the size of its light cone

Yitzchak Shmalo

The precursor of a one-qubit operator W is V^* W V for a quantum circuit V. If M gates of V lie in the light cone of
W, it has a circuit with 2M-1 gates. The paper proves that (2-o(1))M gates are necessary for almost every choice of
the gates, for random pairs of qubits and for brickwork circuits on a chain, up to times exponential in the number of
qubits. For Haar random gates on random pairs before the scrambling time, the value (2+o(1))M was obtained in earlier
work, [doi:10.5281/zenodo.25632195](https://doi.org/10.5281/zenodo.25632195).

- `main.pdf`: the paper
- `main.tex`, `figs/`: source and figures
- `code/`: the programs (Python with numpy) and their output. `run3.sh` produces `b3.out`, `sim.json` is written by
  `simulate.py` and `sim2.json` by `simulate2.py`; `mkfigs.py` and `mkfigs2.py` write the figure files from them.

[Download the paper](https://raw.githubusercontent.com/yspennstate/precursor-circuit-complexity-factor-two/main/main.pdf)
