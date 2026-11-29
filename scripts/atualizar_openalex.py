#!/usr/bin/env python3
"""Gera data/openalex.json a partir da API pública do OpenAlex (só biblioteca padrão).

Conteúdo do JSON: indicadores do autor, citações por ano, obras mais citadas, quem cita
(países, instituições, autores) e a rede de coautores (com o layout já calculado).
Executado todo mês pelo GitHub Actions (.github/workflows/openalex.yml); pode rodar à mão:
    python scripts/atualizar_openalex.py
Chave opcional da API: variável de ambiente OPENALEX_API_KEY.
"""
import json, math, os, random, re, sys, time, unicodedata, urllib.parse, urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

AUTHOR = "A5076449646"
API = "https://api.openalex.org"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "openalex.json")
NET_TYPES = "article|review"   # a rede conta artigos em periódicos (preprints duplicariam a contagem)
MIN_JOINT = 2                  # coautor entra na rede com 2 ou mais artigos em comum
MAX_NODES = 70
UEM, UTFPR = "I123443094", "I1283613182"


def get(path, **params):
    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        params["api_key"] = key
    url = API + path + "?" + urllib.parse.urlencode(params, safe=":|,!*")
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mbelancon-site-updater"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if i == 3:
                raise
            time.sleep(2 ** (i + 1))


def all_works(filt, select):
    """Percorre todas as páginas (cursor) de /works."""
    out, cursor = [], "*"
    while cursor:
        d = get("/works", filter=filt, select=select, **{"per-page": 200, "cursor": cursor})
        out += d["results"]
        cursor = d["meta"].get("next_cursor")
    return out


def short_id(u):
    return u.rsplit("/", 1)[-1] if u else u


def strip(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def abbrev(name):
    """'Luís Carlos Malacarne' -> ('L. C. Malacarne', chave sem acento)."""
    toks = re.findall(r"[^\s.]+", name)
    if len(toks) < 2:
        return name, strip(name).lower()
    ini = [t[0].upper() for t in toks[:-1] if not t[0].islower()]
    disp = " ".join(i + "." for i in ini) + " " + toks[-1]
    return disp.strip(), strip(disp).lower()


# ---------------------------------------------------------------- layout da rede
RING = [(1, 338), (2, 300), (3, 248), (4, 212), (5, 190), (7, 166), (9, 146), (10, 138), (11, 132), (13, 124), (14, 118), (15, 112)]


def ring_radius(c):
    if c >= 15:
        return max(105, 112 - 6 * (c - 15))
    for (a, ra), (b, rb) in zip(RING, RING[1:]):
        if a <= c <= b:
            return ra + (rb - ra) * (c - a) / (b - a)
    return RING[0][1]


def layout(nodes, links, W=860, H=790, me_r=50.5):
    """Mini simulação de forças: anel por nº de artigos, atração por coautoria, colisão."""
    cx, cy = W / 2, H / 2 - 5
    rnd = random.Random(42)
    order = sorted(nodes, key=lambda n: (n["grp"], -n["n"], n["name"]))
    pos = {}
    for i, n in enumerate(order):
        a = 2 * math.pi * i / len(order) + rnd.uniform(-.05, .05)
        R = ring_radius(n["n"])
        n["R"], n["r"] = R, round(8.2 * math.sqrt(n["n"]), 1)
        pos[n["name"]] = [cx + R * math.cos(a), cy + R * math.sin(a)]
    adj = defaultdict(list)
    for a, b, w in links:
        adj[a].append((b, w)); adj[b].append((a, w))
    for it in range(500):
        k = 1 - it / 500
        for n in nodes:
            p = pos[n["name"]]
            fx = fy = 0.0
            for b, w in adj[n["name"]]:        # atração entre quem assina junto
                q = pos[b]
                fx += (q[0] - p[0]) * 0.004 * w; fy += (q[1] - p[1]) * 0.004 * w
            for o in nodes:                    # repulsão geral: espalha pelo círculo
                if o is n:
                    continue
                q = pos[o["name"]]
                ex, ey = p[0] - q[0], p[1] - q[1]
                e2 = ex * ex + ey * ey + 25
                fx += ex / e2 * 260; fy += ey / e2 * 260
            dx, dy = p[0] - cx, p[1] - cy
            d = math.hypot(dx, dy) or 1
            fx += (n["R"] - d) * dx / d * 0.35; fy += (n["R"] - d) * dy / d * 0.35   # anel
            p[0] += fx * k * 0.5; p[1] += fy * k * 0.5
        for i, a in enumerate(nodes):          # colisão
            pa = pos[a["name"]]
            for b in nodes[i + 1:]:
                pb = pos[b["name"]]
                dx, dy = pb[0] - pa[0], pb[1] - pa[1]
                d = math.hypot(dx, dy) or 0.01
                m = a["r"] + b["r"] + 4
                if d < m:
                    s = (m - d) / 2 / d
                    pa[0] -= dx * s; pa[1] -= dy * s; pb[0] += dx * s; pb[1] += dy * s
    return cx, cy, pos


def build_network(works, me_name):
    cnt, inst, name_of, names = Counter(), defaultdict(Counter), {}, defaultdict(Counter)
    pair = Counter()
    for w in works:
        seen = {}
        for a in w["authorships"]:
            aid = short_id(a["author"]["id"])
            if aid == AUTHOR:
                continue
            disp, key = abbrev(a["author"]["display_name"])
            seen[key] = disp
            names[key][a["author"]["display_name"]] += 1
            for i in a.get("institutions", []):
                inst[key][(short_id(i["id"]), i["display_name"], i.get("country_code"))] += 1
        for k in seen:
            cnt[k] += 1; name_of[k] = seen[k]
        ks = sorted(seen)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                pair[(a, b)] += 1
    keys = [k for k, c in cnt.most_common() if c >= MIN_JOINT][:MAX_NODES]
    nodes = []
    for k in keys:
        top = inst[k].most_common(1)
        iid, iname, cc = top[0][0] if top else (None, "", None)
        grp = "uem" if iid == UEM else "utf" if iid == UTFPR else "br" if cc == "BR" else "ext"
        nodes.append({"name": name_of[k], "key": k, "n": cnt[k], "grp": grp, "inst": iname})
    kset = {n["key"]: n["name"] for n in nodes}
    links = [(kset[a], kset[b], w) for (a, b), w in pair.items() if a in kset and b in kset and w >= MIN_JOINT]
    cx, cy, pos = layout(nodes, links)
    xs = [pos[n["name"]][0] for n in nodes]
    return {
        "W": 860, "H": 790, "me": [round(cx), round(cy), 50.5], "me_n": len(works),
        "nodes": [[n["name"], n["n"], n["grp"], n["r"], round(pos[n["name"]][0], 1), round(pos[n["name"]][1], 1), n["inst"]] for n in nodes],
        "links": [[a, b, w] for a, b, w in sorted(links, key=lambda l: (-l[2], l[0], l[1]))],
    }


# ---------------------------------------------------------------- indicadores
def main():
    au = get("/authors/" + AUTHOR)
    me_name = au["display_name"]
    yrs = {c["year"]: c for c in au["counts_by_year"]}
    by_year = [{"y": y, "works": yrs[y]["works_count"], "cites": yrs[y]["cited_by_count"]} for y in sorted(yrs)]

    mine = all_works("author.id:" + AUTHOR, "id,title,publication_year,cited_by_count,doi,type,primary_location,authorships")
    ids = [short_id(w["id"]) for w in mine]
    top = sorted(mine, key=lambda w: -w["cited_by_count"])[:6]
    top_works = [{"t": w["title"], "y": w["publication_year"], "c": w["cited_by_count"], "doi": w.get("doi"),
                  "v": ((w.get("primary_location") or {}).get("source") or {}).get("display_name")} for w in top]

    citing = {}
    for i in range(0, len(ids), 50):
        for w in all_works("cites:" + "|".join(ids[i:i + 50]), "id,authorships"):
            citing[w["id"]] = w
    co_keys = set()
    countries, insts, auths, ainst = Counter(), Counter(), Counter(), {}
    n_cit = 0
    for w in citing.values():
        if any(short_id(a["author"]["id"]) == AUTHOR for a in w["authorships"]):
            continue                                    # autocitação
        n_cit += 1
        cs, is_, as_ = set(), {}, {}
        for a in w["authorships"]:
            as_[short_id(a["author"]["id"])] = a["author"]["display_name"]
            for i in a.get("institutions", []):
                is_[short_id(i["id"])] = i["display_name"]
                if i.get("country_code"):
                    cs.add(i["country_code"])
        countries.update(cs)
        for k, v in is_.items():
            insts[(k, v)] += 1
        for k, v in as_.items():
            auths[(k, v)] += 1
    net_works = [w for w in mine if w["type"] in NET_TYPES.split("|")]
    network = build_network(net_works, me_name)
    coauthor_ids = {short_id(a["author"]["id"]) for w in net_works for a in w["authorships"]}
    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "author": {"id": AUTHOR, "name": me_name, "works": au["works_count"], "cited_by": au["cited_by_count"],
                   "h": au["summary_stats"]["h_index"], "i10": au["summary_stats"]["i10_index"]},
        "by_year": by_year,
        "top_works": top_works,
        "citing": {
            "works": n_cit,
            "countries": [{"id": k, "n": v} for k, v in countries.most_common(15)],
            "institutions": [{"id": k[0], "name": k[1], "n": v} for k, v in insts.most_common(15)],
            "authors": [{"id": k[0], "name": k[1], "n": v, "co": k[0] in coauthor_ids} for k, v in auths.most_common(15)],
        },
        "network": network,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("ok:", n_cit, "obras citantes;", len(network["nodes"]), "coautores na rede")


if __name__ == "__main__":
    main()
