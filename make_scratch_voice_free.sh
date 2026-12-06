#!/bin/bash
# スクラッチチャンスの「声」を作る（外部の無料読み上げ＝Google翻訳の音声→元気な掛け声風に加工）。voice/ に mp3
cd "$HOME/dw-stock-dashboard" || exit 1
mkdir -p voice
FF=/opt/homebrew/bin/ffmpeg
UA="Mozilla/5.0"
gen(){ # 名前 セリフ 速さ 高さ
  local q; q=$(python3 -I -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$2")
  curl -s -A "$UA" "https://translate.google.com/translate_tts?ie=UTF-8&tl=ja&client=tw-ob&q=$q" -o "voice/raw_$1.mp3"
  # 少し高く速く・はっきり・ホールの響き（掛け声風）
  $FF -y -loglevel error -i "voice/raw_$1.mp3" -af "asetrate=24000*$4,aresample=44100,atempo=$3/$4,highpass=f=120,acompressor=threshold=-20dB:ratio=4:attack=5:release=80,aecho=0.8:0.5:60|120:0.25|0.12,volume=2.2,alimiter=limit=0.95" -b:a 128k "voice/$1.mp3"
  rm -f "voice/raw_$1.mp3"; echo "$1 $($FF -i voice/$1.mp3 2>&1 | grep -o 'Duration: [0-9:.]*')"
}
gen vo_chance "スクラッチチャンス！" 1.25 1.12
gen vo_bronze "当たり！" 1.2 1.1
gen vo_silver "当たり！おめでとう！" 1.2 1.1
gen vo_gold "大当たり！おめでとうございます！" 1.2 1.12
