#!/bin/bash
# go.sh <idx 0|1> <out.jpg> names...
cd "$(dirname "$0")/.."; I=$1; O=$2; shift 2
for k in 0 1 2; do python3 -W ignore src/render.py sheet $k 3 $@ > out/sheet_$k.log 2>&1 & done; wait; grep -hE 'ERR|Error|line' out/sheet_*.log | grep -v CUEW | head
mkdir -p out/v; rm -f out/v/*; for n in $@; do for i in $(echo $I | sed 's/./& /g'); do cp out/sheet/${n}_$i.png out/v/; done; done; python3 src/sheet_v.py 0 32 $O
