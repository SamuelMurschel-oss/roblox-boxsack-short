#!/bin/bash
# runbg.sh dir step w h spp jobs : resumable parallel render
cd "$(dirname "$0")/.."; for k in $(seq 0 $(($6-1))); do python3 -W ignore src/render.py run $1 $(($2*$6)) $(($k*$2)) $3 $4 $5 > $1_$k.log 2>&1 & done; wait; tail -qn1 $1_*.log
