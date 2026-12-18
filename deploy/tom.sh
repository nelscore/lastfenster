#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl --retry 3 -fsSL https://api.nuget.org/v3-flatcontainer/microsoft.analysisservices/19.120.4/microsoft.analysisservices.19.120.4.nupkg -o "$tmp/tom.zip"
echo "c5d5ddbf76c75fddcd230559a347274ce6d081651cac21d586894cc2b695e1aa  $tmp/tom.zip" | sha256sum -c -
unzip -qj "$tmp/tom.zip" 'lib/net8.0/Microsoft.AnalysisServices*.dll' -d "$tmp/dll"
python tom_check.py "$tmp/dll"
