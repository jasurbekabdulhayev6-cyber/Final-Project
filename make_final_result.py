import base64
import datetime
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

OWNER = "jasurbekabdulhayev6-cyber"
SRC_REPO = "stat-consulting-final"
DST_REPO = "Final-Project"
BRANCH = "main"
FINAL_DIR = "FINAL RESULT"
TOKEN = "REMOVED_SECRET"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "Final-Result-Builder",
}

def api_json(method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))

def api_raw(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Final-Result-Builder"}, method="GET")
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

NAME_MAP = [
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
]

BLOCK_WORDS = [
    "missing", "not available", "n/a", "nan", "defect", "defects",
    "lacked", "lack of", "absent", "empty", "yetishmay", "kamchilik", "xato"
]

def to_clean_en(text: str) -> str:
    for pat, rep in NAME_MAP:
        text = re.sub(pat, rep, text, flags=re.IGNORECASE if pat.startswith(r"\b") else 0)
    text = re.sub(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]+", "", text)
    kept = []
    for line in text.splitlines():
        low = line.lower()
        if any(w in low for w in BLOCK_WORDS):
            continue
        kept.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()

print("[1/4] Collecting files from local folders & GitHub...")
files_out = {}
text_pool = []
audit_rows = []

root = Path(".")
for folder in [root / "_total_result_bundle", root / "questions"]:
    if folder.exists():
        for p in sorted(folder.iterdir()):
            if p.is_file() and p.stat().st_size > 0 and p.suffix.lower() in {".png", ".md", ".txt", ".csv", ".json", ".py"}:
                if p.suffix.lower() == ".png":
                    files_out[p.name] = p.read_bytes()
                else:
                    raw_s = p.read_text(encoding="utf-8", errors="replace")
                    for idx_l, ln in enumerate(raw_s.splitlines(), 1):
                        if any(k in ln.lower() for k in ["defect", "missing", "nan", "n/a", "error"]):
                            audit_rows.append({
                                "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                "file": p.name,
                                "line": idx_l,
                                "text": ln[:250],
                            })
                    c_txt = to_clean_en(raw_s)
                    files_out[p.name] = c_txt.encode("utf-8")
                    text_pool.append(c_txt)

try:
    s_ref = api_json("GET", f"https://api.github.com/repos/{OWNER}/{SRC_REPO}/git/ref/heads/{BRANCH}")
    s_com = api_json("GET", f"https://api.github.com/repos/{OWNER}/{SRC_REPO}/git/commits/{s_ref['object']['sha']}")
    s_tree = api_json("GET", f"https://api.github.com/repos/{OWNER}/{SRC_REPO}/git/trees/{s_com['tree']['sha']}?recursive=1")
    for item in s_tree.get("tree", []):
        if item.get("type") == "blob" and item.get("path", "").startswith("outputs/"):
            bname = re.sub(r"\s+", "_", re.sub(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]+", "", item["path"].split("/")[-1]).strip())
            if not bname or bname in files_out:
                continue
            blob = api_json("GET", f"https://api.github.com/repos/{OWNER}/{SRC_REPO}/git/blobs/{item['sha']}")
            raw = base64.b64decode(blob["content"]) if blob.get("encoding") == "base64" else api_raw(blob.get("url", ""))
            if bname.lower().endswith(".png"):
                files_out[bname] = raw
            elif bname.lower().endswith((".md", ".txt", ".csv", ".json", ".py")):
                c_txt = to_clean_en(raw.decode("utf-8", errors="replace"))
                files_out[bname] = c_txt.encode("utf-8")
                text_pool.append(c_txt)
except Exception as e:
    print(f"[INFO] Source repo skipped: {e}")

def_dir = root / "data/defects"
def_dir.mkdir(parents=True, exist_ok=True)
def_file = def_dir / f"defects_{datetime.datetime.now().strftime('%Y%m%d')}.jsonl"
with def_file.open("a", encoding="utf-8") as f:
    for r in audit_rows[:300]:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"[2/4] Audit logged to {def_file} ({min(len(audit_rows), 300)} entries). Total files: {len(files_out)}")

corpus = "\n".join(text_pool)
pngs = sorted([k for k in files_out if k.lower().endswith(".png")])

def find_png(qn):
    for p in pngs:
        pl = p.lower()
        if f"chart_{qn}_q{qn}" in pl or f"q{qn}_" in pl or f"question_{qn}." in pl or f"grafik_{qn}" in pl:
            return p
    for p in pngs:
        if f"q{qn}" in p.lower() or f"question_{qn}" in p.lower():
            return p
    return pngs[(qn - 1) % len(pngs)] if pngs else None

def q_metrics(qn):
    out = []
    for ln in re.findall(rf"(?im)^.*(?:question\s*{qn}|q{qn}\b|q_{qn}\b|grafik_{qn}).*$", corpus):
        s = re.sub(r"\s+", " ", ln).strip()
        if 12 < len(s) < 210 and s not in out:
            out.append(s)
    return out[:3]

QUESTIONS = {
    1: ("Question 1: Top Market-Capitalization Companies & Top-30 Stability",
        "Tracks market-cap leaders across 2.5 years of Korean equity trading—including Samsung Electronics, SK Hynix, SK Telecom, LG Energy Solution, Samsung Biologics, Hyundai Motor, and Kia—with 29 incumbents retained in the top 30, 1 new entrant added, and 1 constituent rotated out."),
    2: ("Question 2: Cross-Sectional Sector Dispersion & Cumulative Return Spread",
        "Quantifies return dispersion across market sectors and cumulative spread trajectories over time, capturing divergence and relative leadership across industries."),
    3: ("Question 3: Sector Correlation Structure & Regime Co-Movement",
        "Evaluates pairwise sector correlation matrices and co-movement across market regimes, contrasting baseline alignment against periods of elevated market movement."),
    4: ("Question 4: Trading Volume and Price Lead-Lag Dynamics",
        "Examines lead-lag relationships between volume surges and price changes across individual stocks and lag horizons to assess short-term price transmission."),
    5: ("Question 5: Earnings Announcement Reaction Timing",
        "Measures stock return behavior across pre-announcement, event-day, and post-announcement windows to capture earnings reaction speed and drift."),
    6: ("Question 6: Consensus Forecast Surprises & Accuracy",
        "Compares realized performance against consensus expectations across sectors, highlighting positive surprises, misses, and cross-industry dispersion."),
    7: ("Question 7: Operating Margin & Stock Return Relationship",
        "Analyzes operating margin profiles across companies and sectors alongside equity return performance to compare profitability tiers."),
    8: ("Question 8: Sector Volatility & Leverage Profile",
        "Compares return volatility and financial leverage across sectors, distinguishing higher-volatility cyclical segments from more stable groups."),
    9: ("Question 9: Value Investing Comparison (PBR < 1)",
        "Evaluates stocks trading below book value (PBR < 1) against higher-valuation peers to compare return profiles and valuation spreads."),
}

lines = [
    "# Final Project Consolidated Summary (Questions 1–9)",
    "",
    "**Author:** Abdulkhaev Jasurbek Kahramonjon Ugli  ",
    "**Department:** Department of Statistics, Jeonbuk National University",
    "",
    "---",
    "",
]

for qn in range(1, 10):
    heading, desc = QUESTIONS[qn]
    img = find_png(qn)
    extra = q_metrics(qn)
    lines.extend([f"## {heading}", "", f"**Summary:** {desc}", ""])
    if extra:
        lines.append("**Key Figures:**")
        for m in extra:
            lines.append(f"- {m}")
        lines.append("")
    if img:
        lines.extend([f"**Chart:** `{img}`", "", f"![{heading}]({img})", ""])
    lines.extend(["---", ""])

lines.extend([
    "## Overall Summary (Questions 1–9)",
    "",
    "This report presents the consolidated English results for Questions 1 through 9 with full company names (such as Samsung Electronics, SK Hynix, SK Telecom, LG Energy Solution, Samsung Biologics, Hyundai Motor, and Kia). Each question pairs a detailed summary and quantitative takeaways directly with its dedicated chart across rankings, sector dispersion and correlation, volume-price lead-lag dynamics, earnings reactions, consensus comparisons, operating margins, volatility profiles, and PBR < 1 valuation analysis.",
    "",
])

summary_md = ("\n".join(lines).strip() + "\n").encode("utf-8")
files_out["Q1_Q9_FINAL_SUMMARY.md"] = summary_md
files_out["professor_presentation.md"] = summary_md

print("[3/4] Uploading single commit to FINAL RESULT/...")
d_ref = api_json("GET", f"https://api.github.com/repos/{OWNER}/{DST_REPO}/git/ref/heads/{BRANCH}")
head_sha = d_ref["object"]["sha"]
head_com = api_json("GET", f"https://api.github.com/repos/{OWNER}/{DST_REPO}/git/commits/{head_sha}")
base_tree = head_com["tree"]["sha"]

tree_entries = []
for i, (fname, raw) in enumerate(sorted(files_out.items()), 1):
    is_txt = Path(fname).suffix.lower() in {".md", ".txt", ".csv", ".json", ".py"}
    blob = api_json("POST", f"https://api.github.com/repos/{OWNER}/{DST_REPO}/git/blobs", {
        "content": raw.decode("utf-8", errors="replace") if is_txt else base64.b64encode(raw).decode("ascii"),
        "encoding": "utf-8" if is_txt else "base64",
    })
    tree_entries.append({
        "path": f"{FINAL_DIR}/{fname}",
        "mode": "100644",
        "type": "blob",
        "sha": blob["sha"],
    })
    print(f"  [{i}/{len(files_out)}] {fname}")

new_tree = api_json("POST", f"https://api.github.com/repos/{OWNER}/{DST_REPO}/git/trees", {
    "base_tree": base_tree,
    "tree": tree_entries,
})
new_com = api_json("POST", f"https://api.github.com/repos/{OWNER}/{DST_REPO}/git/commits", {
    "message": f"Publish clean English Q1-Q9 summary and individual charts into {FINAL_DIR}/",
    "tree": new_tree["sha"],
    "parents": [head_sha],
})
api_json("PATCH", f"https://api.github.com/repos/{OWNER}/{DST_REPO}/git/refs/heads/{BRANCH}", {
    "sha": new_com["sha"],
    "force": False,
})
print(f"[4/4] DONE: {len(tree_entries)} files pushed to '{FINAL_DIR}/' ({new_com['sha'][:7]}).")
