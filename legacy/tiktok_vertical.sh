#!/bin/bash
# Make the 9:16 TikTok versions from a finished 16:9 letterboxed edit.
# usage: tiktok_vertical.sh input_16x9.mp4 output_prefix
IN="$1"; OUT="$2"
# full picture, blurred background
ffmpeg -y -i "$IN" -filter_complex "[0:v]crop=1920:874:0:103,split[a][b];[b]scale=-2:1920,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12:saturation=0.9[bg];[a]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -preset slow -profile:v high -r 24 -movflags +faststart -c:a copy "${OUT}_9x16.mp4"
# zoomed: picture ~33% bigger, slightly cropped on the sides (the version we preferred)
ffmpeg -y -i "$IN" -filter_complex "[0:v]crop=1920:874:0:103,split[a][b];[b]scale=-2:1920,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12:saturation=0.9[bg];[a]scale=1440:-2,crop=1080:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -crf 16 -preset slow -profile:v high -r 24 -movflags +faststart -c:a copy "${OUT}_9x16_zoomed.mp4"
