#!/bin/bash
# thumbnail plates, then the whole video (resumes if stopped)
cd "$(dirname "$0")"; export EV_SKILL=/home/user/Claude-blender-skill/.claude/skills/explainer-video EV_HOME=$HOME/.cache/explainer-video EV_QUALITY=cloud EV_ENGINE=CYCLES BLENDER_USER_RESOURCES=$HOME/.cache/explainer-video/blender-user PYTHONDONTWRITEBYTECODE=1
mkdir -p ref
for k in earth space; do [ -f ref/th_$k.png ] || xvfb-run -a $EV_HOME/blender-app/blender -b --python-exit-code 1 --python tools/thumb_bg.py -- $k $PWD/ref/th_$k.png 100 32 > logs/th_$k.log 2>&1; done
$EV_HOME/venv/bin/python tools/thumb.py ref/th_earth.png ref/th_space.png thumbnail.png
echo "THUMB DONE $(date +%T)"
python3 $EV_SKILL/ev.py render $PWD --engine CYCLES --quality cloud
echo "RENDER EXIT $? $(date +%T)"
