#!/usr/bin/env bash
#
# splice-diagrams.sh: adds SVG embed references to chapter markdown files.
# Idempotent: a chapter that already references a diagram is skipped, so
# re-running it on the current site changes nothing.
#
# Insertion logic: for each target, find the closing `---` of the front
# matter, then the first line matching the target's anchor regex after it,
# and insert the embed (plus a blank line) before that line. Each anchor is
# the line that follows the embed in the published chapter. An anchor that
# matches nothing is an error, so a figure is never dropped in the wrong
# place.
#
# Targets are exact file paths, not globs, so a chapter renumbering can
# never send a diagram into the wrong page. A target whose chapter or
# diagram file is missing is an error too.
#
# Usage:
#     ./scripts/splice-diagrams.sh
#     git diff       # review the splices

set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

fail=0
tmp=""
trap 'if [[ -n "$tmp" ]]; then rm -f "$tmp"; fi' EXIT

splice() {
    local file="$1"
    local diagram="$2"
    local alt_text="$3"
    local anchor_regex="$4"

    if [[ ! -f "$file" ]]; then
        printf 'ERROR: chapter %s not found\n' "$file" >&2
        fail=1
        return 0
    fi
    if [[ ! -f "assets/diagrams/${diagram}" ]]; then
        printf 'ERROR: diagram assets/diagrams/%s not found\n' "$diagram" >&2
        fail=1
        return 0
    fi

    if grep -qF "$diagram" "$file"; then
        printf 'SKIP: %s already references %s\n' "$file" "$diagram"
        return 0
    fi

    # Front matter close (second --- line); 0 if no front matter.
    local fm_close
    fm_close=$(awk '/^---[[:space:]]*$/ {n++; if (n==2) {print NR; exit}}' "$file")
    fm_close=${fm_close:-0}

    # First line matching anchor_regex after the front matter.
    local anchor_line
    anchor_line=$(awk -v start="$fm_close" -v pat="$anchor_regex" '
        NR > start && $0 ~ pat { print NR; exit }
    ' "$file")

    if [[ -z "${anchor_line:-}" ]]; then
        printf 'ERROR: %s: no line matches anchor %s for %s\n' "$file" "$anchor_regex" "$diagram" >&2
        fail=1
        return 0
    fi

    local embed="![${alt_text}]({{ '/assets/diagrams/${diagram}' | relative_url }})"
    # Write to a temp file, then copy the content back over the chapter so
    # the chapter keeps its own mode and ownership (mv would install the
    # temp file's 0600 mode). The EXIT trap removes the temp file if a
    # step fails part way.
    tmp=$(mktemp "${file}.splice.XXXXXX")
    awk -v line="$anchor_line" -v embed="$embed" '
        NR == line { print embed; print "" }
        { print }
    ' "$file" > "$tmp"
    cat "$tmp" > "$file"
    rm -f "$tmp"
    printf 'SPLICED: %s <- %s (before line %d)\n' "$file" "$diagram" "$anchor_line"
}

printf '=== Splicing diagram embeds ===\n'

splice "_docs/06-progressive-delivery-mtls.md" \
    "11-istio-mesh.svg" \
    "The service mesh: sidecars, mTLS, and traffic management" \
    "^## Canarying a contract"

splice "_docs/07-elastic-and-resilient.md" \
    "12-hpa-vs-keda.svg" \
    "Standard CPU/memory autoscaling versus event-driven scaling" \
    "^Scale-to-zero is what makes"

splice "_docs/07-elastic-and-resilient.md" \
    "12-keda-http-addon.svg" \
    "Scaling on HTTP request volume with the KEDA HTTP add-on" \
    "^The HTTP scaler goes on the"

if (( fail )); then
    printf '\nFailed: fix the target paths above.\n' >&2
    exit 1
fi
printf '\nDone. Review with: git diff\n'
