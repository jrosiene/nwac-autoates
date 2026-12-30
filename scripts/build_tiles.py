"""Merge per-zone MBTiles map sheets into one XYZ tile pyramid per layer.

    python scripts/build_tiles.py <folder of .mbtiles> <output site folder>

File names decide the layer:
    ates_v3_vs_v2_*.mbtiles -> tiles/v3_vs_v2
    ates_v3_*.mbtiles       -> tiles/v3
    ates_nwac_*.mbtiles     -> tiles/v2   (v2 sheets, including any _north_half/_south_half splits)
Where zones overlap, tiles are alpha-composited.
"""
import io, os, sqlite3, sys, glob, json
from PIL import Image


def layer_of(name):
    if name.startswith("ates_v3_vs_v2_"): return "v3_vs_v2"
    if name.startswith("ates_v3_"): return "v3"
    if name.startswith("ates_nwac_"): return "v2"
    return None


def main(src, out):
    groups = {}
    for f in sorted(glob.glob(os.path.join(src, "*.mbtiles"))):
        lay = layer_of(os.path.basename(f))
        if lay: groups.setdefault(lay, []).append(f)
    stats = {}
    for lay, files in groups.items():
        tiles = {}
        for f in files:
            con = sqlite3.connect(f)
            for z, x, y, d in con.execute("select zoom_level, tile_column, tile_row, tile_data from tiles"):
                key = (z, x, (1 << z) - 1 - y)  # MBTiles rows are TMS; web maps want XYZ
                if key in tiles:
                    a = Image.open(io.BytesIO(tiles[key])).convert("RGBA")
                    a.alpha_composite(Image.open(io.BytesIO(d)).convert("RGBA"))
                    buf = io.BytesIO(); a.save(buf, "PNG"); tiles[key] = buf.getvalue()
                else:
                    tiles[key] = d
            con.close()
        for (z, x, y), d in tiles.items():
            p = os.path.join(out, "tiles", lay, str(z), str(x))
            os.makedirs(p, exist_ok=True)
            with open(os.path.join(p, f"{y}.png"), "wb") as fh: fh.write(d)
        zs = sorted({k[0] for k in tiles})
        stats[lay] = {"sheets": len(files), "tiles": len(tiles), "zooms": f"{zs[0]}-{zs[-1]}"}
        print(lay, stats[lay], flush=True)
    os.makedirs(os.path.join(out, "tiles"), exist_ok=True)
    with open(os.path.join(out, "tiles", "stats.json"), "w") as fh: json.dump(stats, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
