#!/bin/sh
set -eu
python deploy/package.py
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(cd deploy && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags="-s -w" -o "$tmp/lastfenster" server.go)
(cd deploy/image && go run archive.go "$tmp/lastfenster" "$tmp/image.tar")
gzip -n -c "$tmp/image.tar" > Lastfenster-linux-amd64.tar.gz
