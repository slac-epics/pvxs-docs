#!/usr/bin/env bash
# Installs the newest build of the documentation website into SITE_DIR when it has changed.
# Removes only files that an earlier run installed, so other files in SITE_DIR stay.
# Run it from cron, for example every 15 minutes: */15 * * * * /path/to/install-pvxs-docs.sh
set -euo pipefail
umask 002

URL=https://github.com/slac-epics/pvxs-docs/releases/download/site
SITE_DIR=${PVXS_DOCS_SITE_DIR:-/sdf/data/ad/public_html/secureepics}
STATE_DIR=${PVXS_DOCS_STATE_DIR:-$HOME/.local/state/pvxs-docs-install}    # this job's own files; not served

mkdir -p "$STATE_DIR"
exec 9> "$STATE_DIR/lock"
flock -n -E 75 9 || { [ $? -eq 75 ] && exit 0; exit 1; }    # 75: the previous run is still going

work=$(mktemp -d "$STATE_DIR/run.XXXXXX")
trap 'rm -rf "$work"' EXIT
cd "$work"

fetch() { curl -fsSL --retry 3 --connect-timeout 30 --max-time 600 -o "$1" "$URL/$1"; }

fetch pvxs-docs-site.tar.gz.sha256
if cmp -s pvxs-docs-site.tar.gz.sha256 "$STATE_DIR/installed.sha256"; then
    exit 0
fi

fetch pvxs-docs-site.tar.gz
sha256sum --check --quiet pvxs-docs-site.tar.gz.sha256

mkdir site
tar -xzf pvxs-docs-site.tar.gz -C site --no-same-owner
test -f site/index.html
(cd site && find . -type f -printf '%P\n' | LC_ALL=C sort) > installed.files

rsync -rlt --omit-dir-times --chmod=D2775,F664 --delay-updates site/ "$SITE_DIR/"

if [ -f "$STATE_DIR/installed.files" ]; then
    LC_ALL=C comm -23 "$STATE_DIR/installed.files" installed.files > removed.files
    cd "$SITE_DIR"
    xargs -r -d '\n' rm -f -- < "$work/removed.files"
    { grep / "$work/removed.files" || true; } | sed 's#/[^/]*$##' | LC_ALL=C sort -u -r |
        while IFS= read -r dir; do rmdir -p --ignore-fail-on-non-empty -- "$dir" 2> /dev/null || true; done
    cd "$work"
fi

cp installed.files "$STATE_DIR/installed.files"
cp pvxs-docs-site.tar.gz.sha256 "$STATE_DIR/installed.sha256"
