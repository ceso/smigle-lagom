#!/usr/bin/env bash
# .github/scripts/next_version.sh

set -euo pipefail

first_version="v1.0.0"
last_version="$(git describe --tags --abbrev=0 --match 'v[0-9]*.[0-9]*.[0-9]*' 2>/dev/null || true)"

if [[ -z "${last_version}" ]]; then
  echo "${first_version}"
  exit 0
fi

if [[ "$(git rev-list --count "${last_version}..HEAD")" -eq 0 ]]; then
  exit 0
fi

subjects="$(git log --format=%s "${last_version}..HEAD")"
bodies="$(git log --format=%b "${last_version}..HEAD")"
IFS=. read -r major feature minor <<< "${last_version#v}"

if grep -qE '^[a-z]+(\([^)]*\))?!:' <<< "${subjects}" || grep -q '^BREAKING CHANGE:' <<< "${bodies}"; then
  echo "v$((major + 1)).0.0"
elif grep -qE '^feature(\([^)]*\))?:' <<< "${subjects}"; then
  echo "v${major}.$((feature + 1)).0"
else
  echo "v${major}.${feature}.$((minor + 1))"
fi

# eof
