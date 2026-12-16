#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
npm ci --ignore-scripts
npm run build
echo "Open Module_18.html in your browser for the offline demo."
