cd "/Users/home/Movies/Crew Call/previz/no_dark"; python3 make_cd.py && python3 film3.py && python3 sheet.py "$@" 2>&1 | grep -v "^  \|^Trace\|^---\|xception\|Broken"; exit 0
