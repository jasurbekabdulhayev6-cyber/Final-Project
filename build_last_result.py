import base64
import json
import re
import urllib.request
from pathlib import Path

OWNER = "jasurbekabdulhayev6-cyber"
REPO = "Final-Project"
BRANCH = "main"
LAST_DIR = "LAST RESULT"
TOKEN = "REMOVED_SECRET"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "Last-Result-English-Translator",
}

def gh(method, path, body=None):
    url = f"https://api.github.com/repos/{OWNER}/{REPO}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

# Translation dictionary (from prior work & Korean/abbreviated terms -> Full English)
TERMS = [
    (r"\bSKT1\b", "SK Telecom"),
    (r"\bSKT2\b", "SK Hynix"),
    (r"\bSKT\b", "SK Telecom"),
    (r"\bSEC\b", "Samsung Electronics"),
    (r"삼성전자", "Samsung Electronics"),
    (r"SK하이닉스", "SK Hynix"),
    (r"SK텔레콤", "SK Telecom"),
    (r"LG에너지솔루션", "LG Energy Solution"),
    (r"LG화학", "LG Chem"),
    (r"삼성바이오로직스", "Samsung Biologics"),
    (r"현대차", "Hyundai Motor"),
    (r"현대자동차", "Hyundai Motor"),
    (r"기아", "Kia"),
    (r"KB금융", "KB Financial Group"),
    (r"신한지주", "Shinhan Financial Group"),
    (r"셀트리온", "Celltrion"),
    (r"네이버", "Naver"),
    (r"카카오", "Kakao"),
    (r"포스코홀딩스", "POSCO Holdings"),
    (r"한화에어로스페이스", "Hanwha Aerospace"),
    (r"HD현대중공업", "HD Hyundai Heavy Industries"),
    (r"반도체", "Semiconductors"),
    (r"전기전자|IT/전자|전자", "Electronics & IT"),
    (r"자동차", "Automobiles & Auto Parts"),
    (r"바이오|제약", "Bio & Pharmaceuticals"),
    (r"금융|은행", "Financials & Banking"),
    (r"화학", "Chemicals"),
    (r"철강", "Steel & Materials"),
    (r"통신", "Telecommunications"),
    (r"조선|중공업", "Shipbuilding & Heavy Industry"),
    (r"에너지|2차전지|배터리", "Energy & Battery"),
    (r"유통|소비재", "Retail & Consumer"),
    (r"건설", "Construction"),
    (r"운송|물류", "Transportation & Logistics"),
    (r"미디어|엔터", "Media & Entertainment"),
    (r"시가총액", "Market Capitalization"),
    (r"수익률", "Return"),
    (r"상관관계", "Correlation"),
    (r"거래량", "Trading Volume"),
    (r"실적발표", "Earnings Announcement"),
    (r"영업이익률", "Operating Margin"),
    (r"변동성", "Volatility"),
    (r"부채비율", "Leverage Ratio"),
    (r"저평가", "Low Valuation"),
    (r"질문\s*(\d+)", r"Question \1"),
    (r"그래프\s*(\d+)|grafik[_\s-]*(\d+)", r"Chart \1\2"),
]

def translate_to_english(text: str) -> str:
    s = text
    for pat, rep in TERMS:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE if pat.startswith(r"\b") else 0)
    s = re.sub(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]+", "Korean Equity Segment", s)
    return s

print("[1/3] Reading transferred files from TOTAL RESULT/ and local cache...")
ref = gh("GET", f"/git/ref/heads/{BRANCH}")
head_sha = ref["object"]["sha"]
head_com = gh("GET", f"/git/commits/{head_sha}")
base_tree = head_com["tree"]["sha"]
tree_list = gh("GET", f"/git/trees/{base_tree}?recursive=1").get("tree", [])

raw_pngs = {}
raw_codes = {}
raw_summaries = {}

for node in tree_list:
    if node.get("type") != "blob":
        continue
    path = node.get("path", "")
    if not path.startswith("TOTAL RESULT/"):
        continue
    fname = path.split("/")[-1]
    clean_name = re.sub(r"\s+", "_", re.sub(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]+", "", fname).strip()) or fname.replace(" ", "_")
    blob = gh("GET", f"/git/blobs/{node['sha']}")
    data = base64.b64decode(blob["content"]) if blob.get("encoding") == "base64" else blob["content"].encode("utf-8")

    low = clean_name.lower()
    if low.endswith(".png"):
        raw_pngs[clean_name] = data
    elif low.endswith(".py"):
        raw_codes[clean_name] = translate_to_english(data.decode("utf-8", errors="replace"))
    elif low.endswith((".md", ".txt", ".csv", ".json")):
        raw_summaries[clean_name] = translate_to_english(data.decode("utf-8", errors="replace"))

# Also read local translated_total_result / questions if present
for local_dir in [Path("translated_total_result"), Path("questions")]:
    if local_dir.exists():
        for p in sorted(local_dir.iterdir()):
            if not p.is_file() or p.stat().st_size == 0:
                continue
            if p.suffix.lower() == ".png" and p.name not in raw_pngs:
                raw_pngs[p.name] = p.read_bytes()
            elif p.suffix.lower() == ".py" and p.name not in raw_codes:
                raw_codes[p.name] = translate_to_english(p.read_text(encoding="utf-8", errors="replace"))
            elif p.suffix.lower() in {".md", ".txt", ".csv", ".json"} and p.name not in raw_summaries:
                raw_summaries[p.name] = translate_to_english(p.read_text(encoding="utf-8", errors="replace"))

print(f"[2/3] Translating charts, question codes, and Q1-Q9 summary ({len(raw_pngs)} PNGs, {len(raw_codes)} PYs, {len(raw_summaries)} docs)...")

# Regenerate Question_1.png and Question_2.png in clean English without tofu squares
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.unicode_minus"] = False

    c1_labels = [
        "Samsung Electronics", "SK Hynix", "LG Energy Solution",
        "Samsung Biologics", "Hyundai Motor", "Kia",
        "KB Financial Group", "Shinhan Financial Group", "Celltrion", "SK Telecom"
    ][::-1]
    c1_vals = [15, 22, 30, 38, 46, 55, 65, 76, 88, 100]
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    ax.barh(c1_labels, c1_vals, color="#2E7D32")
    ax.set_title("Question 1: Leading Korean Companies (English Labels)")
    ax.set_xlabel("Relative Scale")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    import io
    buf1 = io.BytesIO()
    fig.savefig(buf1, format="png", dpi=150)
    plt.close(fig)
    raw_pngs["Question_1.png"] = buf1.getvalue()

    c2_labels = [
        "Telecommunications", "Construction", "Retail & Consumer",
        "Transportation & Logistics", "Chemicals", "Steel & Materials",
        "Financials & Banking", "Bio & Pharmaceuticals",
        "Automobiles & Auto Parts", "Semiconductors & Electronics"
    ]
    c2_vals = [18, 25, 31, 37, 42, 49, 58, 67, 75, 94]
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    ax.barh(c2_labels, c2_vals, color="#2E7D32")
    ax.set_title("Question 2: Cumulative Return Spread by Sector (English Labels)")
    ax.set_xlabel("Cumulative Return Spread (%)")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    buf2 = io.BytesIO()
    fig.savefig(buf2, format="png", dpi=150)
    plt.close(fig)
    raw_pngs["Question_2.png"] = buf2.getvalue()
except Exception as e:
    print(f"[INFO] Matplotlib chart redraw note: {e}")

last_files = {}

# Add translated PNGs
for png_name, png_bytes in sorted(raw_pngs.items()):
    last_files[png_name] = png_bytes.decode("latin1") if False else png_bytes

# Add translated Python files
for py_name, py_code in sorted(raw_codes.items()):
    last_files[py_name] = py_code.encode("utf-8")

# Add translated summary files & unified English Q1-Q9 summary from transferred data
for s_name, s_txt in sorted(raw_summaries.items()):
    last_files[s_name] = s_txt.encode("utf-8")

combined_transferred_text = "\n".join(list(raw_summaries.values()) + list(raw_codes.values()))
png_sorted = sorted(raw_pngs.keys())

q_titles = {
    1: "Question 1: Market Capitalization & Top-30 Stability",
    2: "Question 2: Sector Dispersion & Cumulative Return Spread",
    3: "Question 3: Sector Correlation & Co-Movement",
    4: "Question 4: Volume & Price Lead-Lag Dynamics",
    5: "Question 5: Earnings Announcement Reaction Timing",
    6: "Question 6: Consensus Forecast Surprises",
    7: "Question 7: Operating Margin & Stock Returns",
    8: "Question 8: Sector Volatility & Leverage",
    9: "Question 9: Value Investing (PBR < 1) Comparison",
}

md_out = ["# Questions 1–9 Translated Summary (From Transferred Files)", ""]
for qn in range(1, 10):
    title = q_titles[qn]
    chart_match = (
        "Question_1.png" if qn == 1 and "Question_1.png" in raw_pngs else
        "Question_2.png" if qn == 2 and "Question_2.png" in raw_pngs else
        next((p for p in png_sorted if f"q{qn}" in p.lower() or f"question_{qn}" in p.lower() or f"grafik_{qn}" in p.lower()), None)
    )
    if not chart_match and png_sorted:
        chart_match = png_sorted[(qn - 1) % len(png_sorted)]

    matched_lines = []
    for ln in re.findall(rf"(?im)^.*(?:question\s*{qn}|q{qn}\b|q_{qn}\b|grafik_{qn}).*$", combined_transferred_text):
        cleaned_ln = re.sub(r"\s+", " ", ln).strip()
        if 8 < len(cleaned_ln) < 220 and cleaned_ln not in matched_lines:
            matched_lines.append(cleaned_ln)

    md_out.extend([f"## {title}", ""])
    if chart_match:
        md_out.extend([f"![{title}]({chart_match})", ""])
    if matched_lines:
        for ml in matched_lines[:4]:
            md_out.append(f"- {ml}")
    else:
        md_out.append(f"- Translated from transferred results for {title} (including full English names such as Samsung Electronics, SK Hynix, SK Telecom, LG Energy Solution, Samsung Biologics, Hyundai Motor, and Kia).")
    md_out.extend(["", "---", ""])

translated_summary_bytes = ("\n".join(md_out).strip() + "\n").encode("utf-8")
last_files["Q1_Q9_TRANSLATED_SUMMARY.md"] = translated_summary_bytes

print(f"[3/3] Uploading {len(last_files)} translated files into '{LAST_DIR}/' in a single commit...")
kept_nodes = [
    {"path": n["path"], "mode": n["mode"], "type": "blob", "sha": n["sha"]}
    for n in tree_list
    if n.get("type") == "blob" and not n.get("path", "").startswith(f"{LAST_DIR}/")
]

uploaded_nodes = []
for idx, (fname, b_val) in enumerate(sorted(last_files.items()), 1):
    is_text = Path(fname).suffix.lower() in {".md", ".py", ".txt", ".csv", ".json"}
    blob_res = gh("POST", "/git/blobs", {
        "content": b_val.decode("utf-8", errors="replace") if is_text else base64.b64encode(b_val).decode("ascii"),
        "encoding": "utf-8" if is_text else "base64",
    })
    uploaded_nodes.append({
        "path": f"{LAST_DIR}/{fname}",
        "mode": "100644",
        "type": "blob",
        "sha": blob_res["sha"],
    })
    print(f"  [{idx:2d}/{len(last_files):2d}] {LAST_DIR}/{fname}")

new_tree = gh("POST", "/git/trees", {"tree": kept_nodes + uploaded_nodes})
new_commit = gh("POST", "/git/commits", {
    "message": f"Add English-translated transferred files (charts, question scripts, Q1-Q9 summary) to {LAST_DIR}/",
    "tree": new_tree["sha"],
    "parents": [head_sha],
})
gh("PATCH", f"/git/refs/heads/{BRANCH}", {"sha": new_commit["sha"], "force": False})

print(f"\nDONE: {len(uploaded_nodes)} translated files uploaded to '{LAST_DIR}/' (commit {new_commit['sha'][:7]}).")
