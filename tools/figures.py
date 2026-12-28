"""Paper figures as plain SVG (no plotting dependencies, fully reproducible).

Usage: python3 tools/figures.py EVAL.json OUTDIR
EVAL.json = output of b05_eval.py (per-turn counts). Model-curve figures use the parameters in PARAMS below,
which are the measured pilot values (see paper notes); re-run with new values for the confirmatory data.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

PARAMS = {"N": 10, "P": 2500, "m": 752, "rho_d8": 0.789, "rho_terse": 0.894, "C": 248,
          "ledger_en": 0.742, "ledger_d8": 0.626}
COLORS = {"English": "#4C78A8", "terse English": "#F58518", "D8": "#54A24B", "ledger (English)": "#B279A2",
          "ledger (D8)": "#E45756"}
W, H, L, B, T, R = 720, 400, 70, 50, 40, 160


def svg(title, xlabel, ylabel, body, legend):
    leg = "".join(f'<rect x="{W - R + 15}" y="{T + 20 * i}" width="12" height="12" fill="{c}"/>'
                  f'<text x="{W - R + 32}" y="{T + 20 * i + 11}" font-size="12">{n}</text>' for i, (n, c) in enumerate(legend))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif">'
            f'<rect width="{W}" height="{H}" fill="white"/>'
            f'<text x="{W / 2}" y="22" font-size="15" text-anchor="middle">{title}</text>'
            f'<line x1="{L}" y1="{H - B}" x2="{W - R}" y2="{H - B}" stroke="black"/>'
            f'<line x1="{L}" y1="{T}" x2="{L}" y2="{H - B}" stroke="black"/>'
            f'<text x="{(L + W - R) / 2}" y="{H - 12}" font-size="12" text-anchor="middle">{xlabel}</text>'
            f'<text x="16" y="{(T + H - B) / 2}" font-size="12" text-anchor="middle" transform="rotate(-90 16 {(T + H - B) / 2})">{ylabel}</text>'
            f'{body}{leg}</svg>')


def yaxis(ymax, ticks=5):
    out = ""
    for i in range(ticks + 1):
        v = ymax * i / ticks; y = H - B - (H - B - T) * i / ticks
        out += f'<line x1="{L - 4}" y1="{y}" x2="{W - R}" y2="{y}" stroke="#ddd"/><text x="{L - 8}" y="{y + 4}" font-size="11" text-anchor="end">{(f"{v:.1f}" if ymax < 10 else f"{v:,.0f}")}</text>'
    return out


def bars(rows, key):
    arms = [("en", "English"), ("terse", "terse English"), ("d8", "D8")]
    ymax = max(r[key][a] for r in rows for a, _ in arms) * 1.1
    gw = (W - R - L) / len(rows); bw = gw / 4; body = yaxis(ymax)
    for i, r in enumerate(rows):
        for j, (a, n) in enumerate(arms):
            h = (H - B - T) * r[key][a] / ymax; x = L + i * gw + bw * (j + 0.5)
            body += f'<rect x="{x:.1f}" y="{H - B - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{COLORS[n]}"/>'
        body += f'<text x="{L + i * gw + gw / 2:.1f}" y="{H - B + 14}" font-size="10" text-anchor="middle">{r["id"]}</text>'
    return svg(f"Tokens per message, {len(rows)} real debate turns ({key.split(':')[-1]})", "turn", "tokens",
               body, [(n, COLORS[n]) for _, n in arms])


def curve(series, title, xlabel, ylabel, xs):
    ymax = max(max(v) for v in series.values()) * 1.05; body = yaxis(ymax)
    for n, ys in series.items():
        pts = " ".join(f"{L + (W - R - L) * (x - xs[0]) / (xs[-1] - xs[0]):.1f},{H - B - (H - B - T) * y / ymax:.1f}" for x, y in zip(xs, ys))
        body += f'<polyline points="{pts}" fill="none" stroke="{COLORS[n]}" stroke-width="2.5"/>'
    for x in xs:
        body += f'<text x="{L + (W - R - L) * (x - xs[0]) / (xs[-1] - xs[0]):.1f}" y="{H - B + 14}" font-size="11" text-anchor="middle">{x}</text>'
    return svg(title, xlabel, ylabel, body, [(n, COLORS[n]) for n in series])


def model_reads(R, rho=1.0, ledger=1.0, C=0):
    p = PARAMS; N, P, m = p["N"], p["P"], p["m"]
    return N * R * (P + C) + ledger * rho * N * N * m * R * (R - 1) / 2 + rho * N * R * m


def main(eval_json, outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    d = json.load(open(eval_json)); rows = sorted(d["turns"], key=lambda r: r["id"])
    for key in [k for k in rows[0] if ":" in k]:
        (out / f"fig1-tokens-per-message-{key.split(':')[0]}.svg").write_text(bars(rows, key))
    xs = list(range(1, 9)); p = PARAMS
    (out / "fig2-session-tokens-vs-rounds.svg").write_text(curve({
        "English": [model_reads(r) for r in xs],
        "terse English": [model_reads(r, p["rho_terse"]) for r in xs],
        "D8": [model_reads(r, p["rho_d8"], C=p["C"]) for r in xs],
        "ledger (English)": [model_reads(r, ledger=p["ledger_en"]) for r in xs],
        "ledger (D8)": [model_reads(r, p["rho_d8"], p["ledger_d8"] / p["rho_d8"], C=p["C"]) for r in xs]},
        f"Model: total tokens per debate vs rounds (N={p['N']}, Theorem 1/2/4, pilot parameters)", "rounds R", "tokens", xs))
    ns = list(range(2, 13))
    gain = {"D8": [(1 - p["rho_d8"]) * p["m"] * (n * (2 - 1) / 2 + 1) for n in ns],
            "terse English": [p["C"] for _ in ns]}
    (out / "fig3-break-even.svg").write_text(curve({"D8": gain["D8"], "terse English": gain["terse English"]},
        "Theorem 2 break-even (R=2): saving per call vs codebook cost C (uncached)", "members N", "tokens per call", ns))
    print(sorted(x.name for x in out.iterdir()))


if __name__ == "__main__":
    main(*sys.argv[1:])


def multi_encoder_figure(multi_json, outdir, backend="tiktoken:o200k_base"):
    """Figure 4: terse/en and D8 (guarded)/en token ratio per encoder model."""
    d = json.load(open(multi_json))["encoders"]
    names = [n for n in d if d[n].get(backend) and d[n]["valid"]]
    arms = [("terse/en", "terse English"), ("d8g/en", "D8")]
    body = yaxis(1.0); gw = (W - R - L) / max(len(names), 1); bw = gw / 3
    for i, n in enumerate(names):
        for j, (k, lab) in enumerate(arms):
            v = d[n][backend][k]; h = (H - B - T) * v
            x = L + i * gw + bw * (j + 0.5)
            body += (f'<rect x="{x:.1f}" y="{H - B - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{COLORS[lab]}"/>'
                     f'<text x="{x + bw / 2:.1f}" y="{H - B - h - 4:.1f}" font-size="10" text-anchor="middle">{v:.2f}</text>')
        body += f'<text x="{L + i * gw + gw / 2:.1f}" y="{H - B + 14}" font-size="11" text-anchor="middle">{n} (n={d[n]["valid"]})</text>'
    Path(outdir, "fig4-encoders.svg").write_text(svg(f"Tokens relative to English, by encoder model ({backend.split(':')[-1]})",
                                                     "encoder model", "ratio to English", body, [(l, COLORS[l]) for _, l in arms]))
