#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cat dependencies/large-sources.tar.gz.part-* | tar -xz
sha256sum -c dependencies/sha256sums.txt
