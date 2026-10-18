#!/bin/bash
# Mobile audits exactly as originally run (Lighthouse 13.0.1, Chrome 144, 23 Jan 2026).
# Input: data/urls.txt (one URL per line, no blank lines).
mkdir -p results_json
while IFS= read -r url || [ -n "$url" ]; do
  [ -z "$url" ] && continue
  name=$(echo "$url" | sed 's~https\?://~~g' | sed 's~/~_~g')
  echo "Evaluating Mobile: $url"
  npx lighthouse@13.0.1 "$url" --preset=perf \
    --only-categories=performance,accessibility,best-practices,seo \
    --output=json --output-path="results_json/${name}_mobile.json" --quiet
done < data/urls.txt
