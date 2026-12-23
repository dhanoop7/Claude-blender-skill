#!/bin/bash
# parallel stills: t.sh <scale> "s01:0.2,1" "s02:3" ...  -> chk_<shot>/ and check.png
cd "$(dirname "$0")"; export EV_SKILL=/home/user/Claude-blender-skill/.claude/skills/explainer-video EV_HOME=$HOME/.cache/explainer-video EV_QUALITY=cloud EV_ENGINE=CYCLES PYTHONDONTWRITEBYTECODE=1 BLENDER_USER_RESOURCES=$HOME/.cache/explainer-video/blender-user
sc=$1; shift; rm -rf chk; mkdir -p chk logs
one(){ s=${1%%:*}; xvfb-run -a -s "-screen 0 1280x1024x24" $EV_HOME/blender-app/blender -b --python-exit-code 1 --python tools/run.py -- $s stills ${1#*:} chk $2 > logs/st_$s.log 2>&1; echo "$s rc=$? $(grep -oE '[0-9.]+s$' logs/st_$s.log | tr '\n' ' ')"; grep -E "^\w*Error|Traceback|ASSET FAIL|File .*tools/(shots|fx|kit)" logs/st_$s.log | head; }
export -f one; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one "{}" '$sc
[ -n "$CAP" ] && { $EV_HOME/venv/bin/python tools/post.py stills chk chk_post >/dev/null; D=chk_post; } || D=chk
$EV_HOME/venv/bin/python tools/sheet.py $D check.png ${COLS:-6}
