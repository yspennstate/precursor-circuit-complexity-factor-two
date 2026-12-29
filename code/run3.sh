#!/bin/sh
# simulations for the figures, and the bounds of the table; PY names the python to use
cd "$(dirname "$0")" || exit 1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P="nice -n 12 ${PY:-python3} -u"
$P simulate.py > sim.out 2>&1
$P bounds2.py brick 20 4 1 10,20,30,40,60,80,120 > b3.out 2> b3.err
$P bounds2.py brick 56 4 1 10,16,22,28,40,56 >> b3.out 2>> b3.err
$P bounds2.py pairs 32 4 1 100,200,400,700,1000 >> b3.out 2>> b3.err
$P bounds2.py pairs 64 4 1 200,400,700,1000,1500 >> b3.out 2>> b3.err
$P bounds2.py pairs 64 5 1 1000,1500 >> b3.out 2>> b3.err
echo end >> b3.out
