#!/usr/bin/env bash
# Download the jars listed in deps.txt from Maven Central into $1/<bucket>/.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="$1"
central="${MAVEN_CENTRAL:-https://repo1.maven.org/maven2}"
grep -v '^\s*#' "$here/deps.txt" | sed 's/#.*//' | while read -r bucket coord; do
  [ -z "${bucket:-}" ] && continue
  IFS=: read -r g a v <<<"$coord"
  mkdir -p "$dest/$bucket"
  out="$dest/$bucket/$a-$v.jar"
  if [ ! -s "$out" ]; then
    curl -fsSL --retry 3 -o "$out" "$central/${g//.//}/$a/$v/$a-$v.jar"
  fi
  echo "dep $bucket $coord"
done
