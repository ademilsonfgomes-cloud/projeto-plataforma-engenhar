#!/bin/bash
# Monta o vídeo: cada segmento -> mp4, depois encadeia com fades de 0,5 s
set -e
cd "$(dirname "$0")"
SEGS="fr_01_intro fr_02_fluxo frames_crane frames_fund fr_05_g_lanca fr_06_g_chumb fr_07_g_solo fr_08_g_fs fr_09_g_aco fr_10_verif fr_11_prancha fr_12_memoria fr_13_fim"
mkdir -p clips; i=0; IN=""; FILT=""; off=0; prev="0:v"; XF=0.5
for s in $SEGS; do
  ffmpeg -y -loglevel error -framerate 30 -i $s/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 16 clips/$i.mp4
  d=$(ls $s | wc -l); dur=$(python3 -c "print($d/30)")
  IN="$IN -i clips/$i.mp4"
  if [ $i -gt 0 ]; then
    off=$(python3 -c "print(round($off+$pdur-$XF,3))")
    FILT="$FILT[$prev][$i:v]xfade=transition=fade:duration=$XF:offset=$off[v$i];"; prev="v$i"
  fi
  pdur=$dur; i=$((i+1))
done
ffmpeg -y -loglevel error $IN -filter_complex "${FILT%;}" -map "[$prev]" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -movflags +faststart video.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4
