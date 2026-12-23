#!/bin/bash
# look.sh <from_frame> <to_frame> <out.png>: 16 evenly spaced finished frames
cd "$(dirname "$0")/frames"; mapfile -t F < <(ls *.png | awk -v a=$1 -v b=$2 '{n=$1+0; if(n>=a&&n<b)print}'); N=${#F[@]}; C=16; [ $N -lt 16 ] && C=$N; I=(); f=""; v=""; l=""
for ((i=0;i<C;i++)); do I+=(-i "${F[$((i*N/C))]}"); f+="[$i]scale=200:356[v$i];"; v+="[v$i]"; l+="$((i%8*202))_$((i/8*358))|"; done
ffmpeg -v error -y "${I[@]}" -filter_complex "$f${v}xstack=inputs=$C:layout=${l%|}:fill=black" -frames:v 1 -pix_fmt rgb24 "$3"
