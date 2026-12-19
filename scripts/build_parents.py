# /// script
# requires-python = ">=3.11"
# ///
"""Write parents/places.json from Barret's shared Google Maps list "Parents dinner".

    make parents

The list must stay shared by link. Google has no public API for saved lists, so this
reads the same JSON the Maps web app loads (`entitylist/getlist`). If Google changes it,
the script stops with an error and the committed file is kept.
"""
import json
import pathlib
import sys
import urllib.request

LIST_ID = "dnvOlj_IYfHJlS43DXCUjI_N7IeVow"
SHARE_URL = "https://maps.app.goo.gl/cuupXSkm871YRgEdA"
OUT = pathlib.Path(__file__).resolve().parent.parent / "parents" / "places.json"
URL = (
    "https://www.google.com/maps/preview/entitylist/getlist?authuser=0&hl=en&gl=us&pb="
    + f"!1m4!1s{LIST_ID}!2e1!3m1!1e1!2e2!3e2!4i500!16b1".replace("!", "%21")
)


def parse(text):
    """Turn the getlist response into {title, url, places}. Raises on an unknown shape."""
    data = json.loads(text.split("\n", 1)[1])  # drop the `)]}'` guard line
    lst = data[0]
    places = []
    for item in lst[8]:
        info = item[1]
        address = info[4]
        parts = [p.strip() for p in address.split(",")]
        # "street, town, VA 22030": the town is the part before the state
        town = parts[-2] if len(parts) >= 3 else ""
        street = ", ".join(parts[:-2]) if len(parts) >= 3 else address
        cid = int(info[6][1]) % 2**64  # Maps place id, stored as a signed 64-bit int
        places.append({
            "name": item[2],
            "note": item[3] or "",
            "street": street,
            "town": town,
            "address": address,
            "lat": round(info[5][2], 6),
            "lng": round(info[5][3], 6),
            "url": f"https://www.google.com/maps?cid={cid}",
        })
    if not places:
        raise ValueError("the list has no places")
    return {"title": lst[4], "url": SHARE_URL, "places": places}


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        text = r.read().decode()
    try:
        out = parse(text)
    except (ValueError, IndexError, TypeError, KeyError) as e:
        sys.exit(f"Could not read the Google Maps list ({e!r}); keeping {OUT.name}")
    body = "{\n" + ",\n".join(
        f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in out.items() if k != "places"
    ) + ',\n"places": [\n' + ",\n".join(
        json.dumps(p, ensure_ascii=False) for p in out["places"]
    ) + "\n]}\n"
    OUT.parent.mkdir(exist_ok=True)
    if not OUT.exists() or OUT.read_text() != body:
        OUT.write_text(body)
    print(f"{len(out['places'])} places → {OUT.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    main()
