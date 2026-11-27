#!/usr/bin/env bash
set -euo pipefail
: "${HUGO_VERSION:?pin version}"
: "${HUGO_SHA256:?pin release digest}"
: "${RUNNER_TEMP:?run in CI}"
work=$(mktemp -d "$RUNNER_TEMP/hugo.XXXXXX")
cd "$work"
archive="hugo_${HUGO_VERSION}_linux-amd64.tar.gz"
checks="hugo_${HUGO_VERSION}_checksums.txt"
base="https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}"
for file in "$archive" "$checks"; do
  curl --proto '=https' --tlsv1.2 --fail --silent --show-error --location --retry 3 "$base/$file" -o "$file"
done
awk -v f="$archive" '$2 == f || $2 == "*" f {print}' "$checks" > expected.sha256
test "$(wc -l < expected.sha256)" -eq 1
sha256sum --check expected.sha256
printf "%s  %s\n" "$HUGO_SHA256" "$archive" | sha256sum --check -
tar -xzf "$archive" hugo
chmod +x hugo
printf '%s\n' "$work" >> "$GITHUB_PATH"
