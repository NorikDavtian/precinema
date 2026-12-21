#!/bin/zsh
# run3.sh <out> <flags> ids... : never more than 2 background Blenders on this Mac
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; OUT=$1; FLAG=$2; shift 2; mkdir -p $OUT
busy() { ps -axo command | grep -cE '^[^ ]*MacOS/[Bb]lender .*(-b|--background)( |$)'; }
for i in $@; do
  while (( $(busy) >= 2 )); do sleep 2; done
  "$B" -b --python previz3.py -- scenes3/$i.json $OUT/$i ${=FLAG} > $OUT/$i.log 2>&1 &
  sleep 2
done
wait; for i in $@; do grep -q "previz: done" $OUT/$i.log || { echo "FAILED $i"; grep -A6 Traceback $OUT/$i.log | tail -8; }; done; echo finished
