#!/bin/bash
# 指定したファイルだけを公開リポジトリへ反映（Mac mini で実行）。使い方: push_files.sh "メッセージ" ファイル1 ファイル2 ...
set -u
cd "$HOME/dw-stock-dashboard" || exit 3
MSG="$1"; shift
TOKEN=$(awk '/oauth_token:/{print $2; exit}' "$HOME/.config/gh/hosts.yml")
git add -- "$@"
if git diff --cached --quiet; then echo "no change"; exit 0; fi
git -c user.name="dorayama-mini" -c user.email="y.suzuki1122@gmail.com" commit -q -m "$MSG $(date '+%Y-%m-%d %H:%M')"
git push "https://x-access-token:$TOKEN@github.com/sususuyasusu/dorayama-stock.git" main 2>&1 \
  | sed -E "s#x-access-token:[^@]*@#x-access-token:TOKEN@#g"
git rev-parse HEAD
