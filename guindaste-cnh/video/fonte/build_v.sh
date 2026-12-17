#!/bin/bash
# Monta o vídeo: cada segmento -> mp4, depois encadeia com fades de 0,5 s
set -e
cd "$(dirname "$0")"
SEGS="vfr_01_intro vfr_02_fluxo vframes_crane vframes_fund vfr_05_g_lanca vfr_06_g_chumb vfr_07_g_solo vfr_08_g_fs vfr_09_g_aco vfr_10_verif vfr_11_prancha vfr_12_memoria vfr_13_fim"
mkdir -p vclips; i=0; IN=""; FILT=""; off=0; prev="0:v"; XF=0.5
for s in $SEGS; do
  ffmpeg -y -loglevel error -framerate 30 -i $s/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 16 vclips/$i.mp4
  d=$(ls $s | wc -l); dur=$(python3 -c "print($d/30)")
  IN="$IN -i vclips/$i.mp4"
  if [ $i -gt 0 ]; then
    off=$(python3 -c "print(round($off+$pdur-$XF,3))")
    FILT="$FILT[$prev][$i:v]xfade=transition=fade:duration=$XF:offset=$off[v$i];"; prev="v$i"
  fi
  pdur=$dur; i=$((i+1))
done
ffmpeg -y -loglevel error $IN -filter_complex "${FILT%;}" -map "[$prev]" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -movflags +faststart video_v.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 video_v.mp4
