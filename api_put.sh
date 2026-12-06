#!/bin/bash
# 使い方: api_put.sh "メッセージ" ファイル1 ファイル2 ...  （公開リポジトリへGitHub API経由で1ファイルずつ反映）
cd "$HOME/dw-stock-dashboard" || exit 1
MSG="$1"; shift
for f in "$@"; do
  SHA=$(gh api "repos/sususuyasusu/dorayama-stock/contents/$f" --jq .sha 2>/dev/null) || SHA=""
  B="$TMPDIR/put_body.json"
  if [ -n "$SHA" ]; then
    printf '{"message":"%s","sha":"%s","content":"%s"}' "$MSG" "$SHA" "$(base64 -i "$f" | tr -d '\n')" > "$B"
  else
    printf '{"message":"%s","content":"%s"}' "$MSG" "$(base64 -i "$f" | tr -d '\n')" > "$B"
  fi
  echo "$f $(gh api -X PUT "repos/sususuyasusu/dorayama-stock/contents/$f" --input "$B" --jq .commit.sha | cut -c1-7)"
done
