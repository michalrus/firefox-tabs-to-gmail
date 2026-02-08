#!/usr/bin/env bash
set -euo pipefail

recipient="${1:-${GMAIL_RECIPIENT:-}}"
if [[ -z "${recipient}" ]]; then
	printf 'Usage: %s recipient@example.com\n' "${0##*/}" >&2
	printf 'Or set GMAIL_RECIPIENT in the environment.\n' >&2
	exit 1
fi

if ! command -v jq >/dev/null 2>&1; then
	printf 'Error: jq is required.\n' >&2
	exit 2
fi

if ! command -v wtype >/dev/null 2>&1; then
	printf 'Error: wtype is required.\n' >&2
	exit 2
fi

while IFS= read -r item; do
	title=$(jq -r '.title // ""' <<<"${item}")
	url=$(jq -r '.url // ""' <<<"${item}")

	if [[ -z "${url}" ]]; then
		continue
	fi

	sleep 3
	wtype "c"
	sleep 0.5
	wtype "${recipient}"
	sleep 0.5
	wtype -k Tab
	sleep 0.5
	wtype -k Tab
	sleep 0.5
	wtype "${title}"
	sleep 0.5
	wtype -k Tab
	sleep 0.5
	wtype "${url}"
	sleep 0.5
	wtype -M ctrl -k Return -m ctrl
done < <(jq -c '.[]')
