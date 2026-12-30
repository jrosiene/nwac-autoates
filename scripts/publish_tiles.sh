#!/usr/bin/env bash
# Push the tile pyramids and MBTiles built on jrlab to GitHub.
# Run on jrlab as yourself (it uses your own git/gh login there):
#   bash publish_tiles.sh
set -euo pipefail

WORK="${WORK:-$HOME/claude-science-work/claude-science-bc34f789}"
SITE="$WORK/.cache/site/docs/tiles"
REPO_DIR="${REPO_DIR:-$HOME/nwac-autoates}"
REPO_URL="${REPO_URL:-https://github.com/jrosiene/nwac-autoates.git}"

[ -d "$SITE/v3" ] || { echo "tiles not found at $SITE"; exit 1; }

if [ -d "$REPO_DIR/.git" ]; then git -C "$REPO_DIR" pull --ff-only
else git clone "$REPO_URL" "$REPO_DIR"; fi

mkdir -p "$REPO_DIR/docs/tiles"
rsync -a --delete "$SITE/" "$REPO_DIR/docs/tiles/"

cd "$REPO_DIR"
git add docs/tiles
if git diff --cached --quiet; then echo "tiles unchanged"
else
  git commit -q -m "Add merged ATES tile pyramids (v2, v3, v3 vs v2)"
  git push
fi

# MBTiles map sheets as release downloads (needs the GitHub CLI, logged in).
if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
  TAG=v2026.12
  gh release view "$TAG" >/dev/null 2>&1 || gh release create "$TAG" \
    --title "ATES map sheets, December 2026" \
    --notes "Per-zone MBTiles for CalTopo (Add > Map Sheet). Unvalidated AutoATES output; see README."
  gh release upload "$TAG" --clobber \
    "$WORK"/nwac_ates_v3/*.mbtiles \
    "$WORK"/nwac_ates_v3_vs_v2/*.mbtiles \
    "$WORK"/nwac_ates_v3/ates_v3_summary_by_zone.csv \
    $(ls "$WORK"/.cache/ates/sheets/*.mbtiles | grep -v half)
else
  echo "gh not installed or not logged in: skipped the MBTiles release."
fi
echo "Done. Turn on Pages: repo Settings > Pages > Deploy from branch > main, folder /docs."
