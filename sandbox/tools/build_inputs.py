"""Turn the raw government data files into the small, clean tables the sandbox uses.

You only need this if you want to rebuild data/districts.csv, data/state_survey.csv,
data/state_languages.csv or data/map.json. The clean tables are already in the repo.

    python tools/build_inputs.py

Raw files go in data/raw/ (see data/SOURCES.md for where each one comes from).
"""
import csv
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data"

# Census 2011 numbered the states 1 to 35. These are their names today.
CENSUS_STATE = {
    1: "Jammu and Kashmir", 2: "Himachal Pradesh", 3: "Punjab", 4: "Chandigarh", 5: "Uttarakhand",
    6: "Haryana", 7: "Delhi", 8: "Rajasthan", 9: "Uttar Pradesh", 10: "Bihar", 11: "Sikkim",
    12: "Arunachal Pradesh", 13: "Nagaland", 14: "Manipur", 15: "Mizoram", 16: "Tripura",
    17: "Meghalaya", 18: "Assam", 19: "West Bengal", 20: "Jharkhand", 21: "Odisha",
    22: "Chhattisgarh", 23: "Madhya Pradesh", 24: "Gujarat",
    25: "Dadra and Nagar Haveli and Daman and Diu", 26: "Dadra and Nagar Haveli and Daman and Diu",
    27: "Maharashtra", 28: "Andhra Pradesh", 29: "Karnataka", 30: "Goa", 31: "Lakshadweep",
    32: "Keralam", 33: "Tamil Nadu", 34: "Puducherry", 35: "Andaman and Nicobar Islands",
}
# Telangana was carved out of Andhra Pradesh in 2014, and Ladakh out of Jammu & Kashmir in 2019.
TELANGANA_DISTRICTS = range(532, 542)
LADAKH_DISTRICTS = (3, 4)

ALIASES = {
    "andaman nicobar": "Andaman and Nicobar Islands",
    "andaman nicobar islands": "Andaman and Nicobar Islands",
    "dadra nagar haveli and daman diu": "Dadra and Nagar Haveli and Daman and Diu",
    "dadra nagar haveli daman diu": "Dadra and Nagar Haveli and Daman and Diu",
    "dadra nagar haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "daman diu": "Dadra and Nagar Haveli and Daman and Diu",
    "nct delhi": "Delhi",
    "jammu kashmir": "Jammu and Kashmir",
    "kerala": "Keralam",  # renamed on 25 August 2026
}


def state_name(raw, known):
    """Match a state's spelling in a raw file to the spelling in data/states.csv."""
    key = " ".join(re.sub(r"[^a-z ]", " ", raw.lower().replace("&", " ")).split())
    key_no_and = " ".join(w for w in key.split() if w != "and")
    lookup = {" ".join(w for w in s.lower().split() if w != "and"): s for s in known}
    if key_no_and in lookup:
        return lookup[key_no_and]
    for alias, name in ALIASES.items():
        if key_no_and == " ".join(w for w in alias.split() if w != "and"):
            return name
    raise KeyError(f"Unknown state name: {raw!r}")


def build_districts(known):
    pca = pd.read_csv(RAW / "census2011" / "pca-full.csv", low_memory=False)
    pca = pca[pca["Level"] == "DISTRICT"]
    edu = pd.read_csv(RAW / "census2011" / "india-districts-census-2011.csv")
    graduate = (edu["Graduate_Education"] / edu["Total_Education"]).tolist()
    graduate = dict(zip(edu["District code"], graduate))

    rows = []
    for (st, dist), g in pca.groupby(["State", "District"]):
        state = CENSUS_STATE[int(st)]
        if int(dist) in TELANGANA_DISTRICTS:
            state = "Telangana"
        if int(dist) in LADAKH_DISTRICTS:
            state = "Ladakh"
        assert state in known, state
        row = {"district_code": int(dist), "district": str(g["Name"].iloc[0]).strip(), "state": state}
        for area in ("Rural", "Urban"):
            r = g[g["TRU"] == area].iloc[0]
            for sex in ("M", "F"):
                p = f"{area.lower()}_{sex.lower()}"
                people = r[f"TOT_{sex}"]
                seven_plus = people - r[f"{sex}_06"]
                workers = r[f"TOT_WORK_{sex}"]
                row[f"{p}_people"] = int(people)
                row[f"{p}_literate"] = round(r[f"{sex}_LIT"] / seven_plus, 4) if seven_plus else 0
                row[f"{p}_work"] = round(workers / seven_plus, 4) if seven_plus else 0
                for kind, code in (("farmer", "CL"), ("farm_labour", "AL"), ("home_industry", "HH")):
                    n = r[f"MAIN_{code}_{sex}"] + r[f"MARG_{code}_{sex}"]
                    row[f"{p}_{kind}"] = round(n / workers, 4) if workers else 0
        row["graduate_share"] = round(graduate[int(dist)], 4)
        rows.append(row)
    df = pd.DataFrame(rows).sort_values("district_code")
    assert len(df) == 640 and df["state"].nunique() == 36
    df.to_csv(OUT / "districts.csv", index=False)
    return df


SURVEY = {
    "18.": "women_internet", "19.": "men_internet", "123.": "women_phone", "122.": "women_bank",
    "14.": "women_literate", "15.": "men_literate", "16.": "women_school10", "17.": "men_school10",
    "2.": "under15",
}


def build_state_survey(known):
    """NFHS-5 (2019-21) by state, urban and rural."""
    out = {}
    with open(RAW / "nfhs5" / "NFHS-5-States.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            number = r["indicator"].split(" ")[0]
            if number not in SURVEY:
                continue
            state = "India" if r["state"] == "India" else state_name(r["state"], known)
            for area in ("urban", "rural", "total"):
                text = re.sub(r"[()*]", "", r[f"nfhs5_{area}"]).strip()
                out.setdefault(state, {})[f"{SURVEY[number]}_{area}"] = float(text) if text else None
    df = pd.DataFrame.from_dict(out, orient="index").rename_axis("state").reset_index()
    for name in SURVEY.values():  # a few small territories have no separate urban or rural figure
        for area in ("urban", "rural"):
            df[f"{name}_{area}"] = df[f"{name}_{area}"].fillna(df[f"{name}_total"])
    assert set(df["state"]) == known | {"India"}, set(df["state"]) ^ (known | {"India"})
    assert df.notna().all().all()
    df.sort_values("state").to_csv(OUT / "state_survey.csv", index=False)


def build_languages(known):
    """Census 2011 mother-tongue shares. Languages under 1% in a state go into 'other'."""
    df = pd.read_parquet(RAW / "language" / "state_language_shares.parquet")
    df = df.assign(state=df["state"].replace({"Jammu and Kashmir and Ladakh": "Jammu and Kashmir"}))
    df["state"] = [state_name(s, known) for s in df["state"]]
    df = df.groupby(["state", "language"], as_index=False)["population"].sum()
    df["share"] = df["population"] / df.groupby("state")["population"].transform("sum")
    # The source file covers undivided Jammu & Kashmir and leaves out Chhattisgarh.
    extra = [("Chhattisgarh", "hindi", 0.836), ("Chhattisgarh", "gondi", 0.040),
             ("Chhattisgarh", "odia", 0.032), ("Chhattisgarh", "other", 0.092),
             ("Ladakh", "ladakhi", 0.70), ("Ladakh", "hindi", 0.10), ("Ladakh", "other", 0.20)]
    df = pd.concat([df[["state", "language", "share"]],
                    pd.DataFrame(extra, columns=["state", "language", "share"])])
    df["language"] = df["language"].replace(
        {"bhili/bhilodi": "bhili", "lushai/mizo": "mizo", "nissi/dafla": "nyishi"})
    df.loc[df["share"] < 0.01, "language"] = "other"
    df = df.groupby(["state", "language"], as_index=False)["share"].sum()
    df["share"] = (df["share"] / df.groupby("state")["share"].transform("sum")).round(4)
    assert set(df["state"]) == known, set(df["state"]) ^ known
    df.sort_values(["state", "share"], ascending=[True, False]).to_csv(
        OUT / "state_languages.csv", index=False)


def build_map(known):
    """State outlines (DataMeet) and major roads (Natural Earth), simplified for drawing."""
    import shapefile
    from shapely.geometry import LineString, shape
    from shapely.ops import unary_union

    reader = shapefile.Reader(str(RAW / "maps" / "Admin2.shp"), encoding="utf-8",
                              encodingErrors="replace")
    states, outlines = {}, []
    for sr in reader.iterShapeRecords():
        geom = shape(sr.shape.__geo_interface__).buffer(0)
        name = state_name(sr.record[0], known)
        outlines.append(geom.simplify(0.02))
        small = geom.simplify(0.004 if geom.area < 0.1 else 0.03)
        parts = list(small.geoms) if small.geom_type == "MultiPolygon" else [small]
        parts = sorted(parts, key=lambda p: -p.area)
        biggest = parts[0].area
        parts = [p for p in parts if p.area > biggest * 0.004][:40]
        states[name] = [[[round(x, 2 if geom.area > 0.1 else 3), round(y, 2 if geom.area > 0.1 else 3)]
                         for x, y in p.exterior.coords] for p in parts]
    assert set(states) == known

    india = unary_union(outlines).buffer(0.02)
    minx, miny, maxx, maxy = india.bounds
    roads = []
    with open(RAW / "maps" / "ne_10m_roads.geojson", encoding="utf-8") as f:
        features = json.load(f)["features"]
    for feature in features:
        g = feature["geometry"]
        if not g or (feature["properties"].get("scalerank") or 99) > 9:
            continue
        lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
        for line in lines:
            if len(line) < 2 or not any(minx <= p[0] <= maxx and miny <= p[1] <= maxy for p in line):
                continue
            inside = LineString([(p[0], p[1]) for p in line]).intersection(india)
            pieces = getattr(inside, "geoms", [inside])
            for piece in pieces:
                if piece.geom_type == "LineString" and piece.length > 0.02:
                    roads.append([[round(x, 2), round(y, 2)]
                                  for x, y in piece.simplify(0.02).coords])
    with open(OUT / "map.json", "w", encoding="utf-8") as f:
        json.dump({"credit": "State outlines: DataMeet India community (CC BY 4.0). "
                             "Roads: Made with Natural Earth (public domain).",
                   "states": states, "roads": roads}, f, separators=(",", ":"))
    print(f"map: {len(states)} states, {len(roads)} road pieces, "
          f"{(OUT / 'map.json').stat().st_size / 1024:.0f} KB")


def main():
    known = set(pd.read_csv(OUT / "states.csv")["state"])
    districts = build_districts(known)
    print(f"districts: {len(districts)} rows")
    build_state_survey(known)
    build_languages(known)
    build_map(known)


if __name__ == "__main__":
    main()
