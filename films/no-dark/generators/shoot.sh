#!/bin/zsh
# shoot.sh "query:name" ... : screenshots of the viewer, with console errors
cd "$(dirname "$0")"; cp ~/code/precinema/viewer/index.html film/
curl -s -o /dev/null http://127.0.0.1:8791/ || (cd film; python3 -m http.server 8791 --bind 127.0.0.1 >/dev/null 2>&1 &); sleep 1
for q in $@; do "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --use-angle=metal --enable-logging=stderr --v=0 --virtual-time-budget=15000 --window-size=${W:-1500,1000} --screenshot="$PWD/probe/v_${q##*:}.png" "http://127.0.0.1:8791/index.html?${q%%:*}" 2>&1 | grep -i "console" | head -4; done
