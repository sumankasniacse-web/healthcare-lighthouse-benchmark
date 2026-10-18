#!/bin/bash
# Desktop audits (Lighthouse 13.0.1, Chrome 144, 22 Jan 2026).
# Same command as the mobile script, with --preset=desktop (1350x940 viewport,
# simulated throttling RTT 40 ms / 10 Mbps, no CPU slowdown). Verified against the
# configSettings stored in the original JSON reports.
# Input: data/urls.txt (one URL per line, no blank lines).
mkdir -p results_json
while IFS= read -r url || [ -n "$url" ]; do
  [ -z "$url" ] && continue
  name=$(echo "$url" | sed 's~https\?://~~g' | sed 's~/~_~g')
  echo "Evaluating Desktop: $url"
  npx lighthouse@13.0.1 "$url" --preset=desktop \
    --only-categories=performance,accessibility,best-practices,seo \
    --output=json --output-path="results_json/${name}_desktop.json" --quiet
done < data/urls.txt
