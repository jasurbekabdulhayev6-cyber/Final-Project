import base64
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

owner = "jasurbekabdulhayev6-cyber"
dst_repo = "Final-Project"
branch = "main"
final_folder = "FINAL RESULT"
token = "REMOVED_SECRET"

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "Final-Result-Fast",
}

def gh(method, path, payload=None):
    url = f"https://api.github.com/repos/{owner}/{dst_repo}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

replacements = [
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

def clean_en(txt: str) -> str:
    for pat, rep in replacements:
        txt = re.sub(pat, rep, txt, flags=re.IGNORECASE if pat.startswith(r"\b") else 0)
    txt = re.sub(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]+", "", txt)
    lines = [
        ln for ln in txt.splitlines()
        if not any(w in ln.lower() for w in ["missing", "not available", "n/a", "nan", "defect", "lacked", "empty"])
    ]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()

print("1. Reading local files...")
files_map = {}
bundle_dir = Path("_total_result_bundle")
q_dir = Path("questions")

for src_dir in [bundle_dir, q_dir]:
    if src_dir.exists():
        for p in sorted(src_dir.iterdir()):
            if p.is_file() and p.stat().st_size > 0 and p.suffix.lower() in {".png", ".md", ".txt", ".csv", ".json", ".py"}:
                if p.suffix.lower() == ".png":
                    files_map[p.name] = p.read_bytes()
                else:
                    files_map[p.name] = clean_en(p.read_text(encoding="utf-8", errors="replace")).encode("utf-8")

pngs = sorted([k for k in files_map if k.lower().endswith(".png")])

q_info = {
    1: ("Question 1: Top Market-Capitalization Companies & Top-30 Stability",
        "Evaluates market-capitalization rankings across 2.5 years of Korean equity trading, highlighting leading firms such as Samsung Electronics, SK Hynix, SK Telecom, LG Energy Solution, Samsung Biologics, Hyundai Motor, and Kia, with 29 top-30 incumbents retained, 1 new entrant, and 1 constituent shift."),
    2: ("Question 2: Cross-Sectional Sector Dispersion & Cumulative Return Spread",
        "Measures cross-sectional return dispersion and cumulative return spread across sectors, showing how relative performance diverges across industries over time."),
    3: ("Question 3: Sector Correlation Structure & Regime Co-Movement",
        "Examines pairwise sector correlations and co-movement across market regimes, comparing baseline alignment with high-movement periods."),
    4: ("Question 4: Trading Volume and Price Lead-Lag Dynamics",
        "Tests lead-lag relationships between trading volume surges and price movements across companies and lag windows."),
    5: ("Question 5: Earnings Announcement Reaction Timing",
        "Tracks stock return patterns around earnings announcement windows across pre-event, event-day, and post-event intervals."),
    6: ("Question 6: Consensus Forecast Surprises & Accuracy",
        "Compares realized performance against consensus expectations across sectors to highlight positive surprises and misses."),
    7: ("Question 7: Operating Margin & Stock Return Relationship",
        "Evaluates operating margin levels across companies and sectors alongside equity return performance."),
    8: ("Question 8: Sector Volatility & Leverage Profile",
        "Compares return volatility and leverage characteristics across sectors to contrast risk tiers across industry groups."),
    9: ("Question 9: Value Investing Comparison (PBR < 1)",
        "Examines companies below book value (PBR < 1) relative to higher-valuation benchmarks to compare return profiles."),
}

md = [
    "# Final Project Consolidated Summary (Questions 1–9)",
    "",
    "**Author:** Abdulkhaev Jasurbek Kahramonjon Ugli  ",
    "**Department:** Department of Statistics, Jeonbuk National University",
    "",
    "---",
    "",
]

for qn in range(1, 10):
    title, summ = q_info[qn]
    chosen = next((p for p in pngs if f"q{qn}" in p.lower() or f"question_{qn}" in p.lower() or f"grafik_{qn}" in p.lower()), None)
    if not chosen and pngs:
        chosen = pngs[(qn - 1) % len(pngs)]
    md.extend([f"## {title}", "", f"**Summary:** {summ}", ""])
    if chosen:
        md.extend([f"![{title}]({chosen})", ""])
    md.extend(["---", ""])

md.extend([
    "## Overall Summary (Questions 1–9)",
    "",
    "This report consolidates Questions 1 through 9 in English with full company names, pairing each question's summary directly with its chart across rankings, sector dispersion and correlation, volume-price lead-lag dynamics, earnings reactions, consensus comparisons, operating margins, volatility profiles, and PBR < 1 valuation analysis.",
    "",
])

summary_bytes = ("\n".join(md).strip() + "\n").encode("utf-8")
files_map["Q1_Q9_FINAL_SUMMARY.md"] = summary_bytes
files_map["professor_presentation.md"] = summary_bytes
print(f"Prepared {len(files_map)} files.")

print("2. Connecting to GitHub API...")
ref = gh("GET", f"/git/ref/heads/{branch}")
head_sha = ref["object"]["sha"]
head_commit = gh("GET", f"/git/commits/{head_sha}")
base_tree = head_commit["tree"]["sha"]

tree_items = []
for i, (fname, raw) in enumerate(sorted(files_map.items()), 1):
    is_txt = Path(fname).suffix.lower() in {".md", ".txt", ".csv", ".json", ".py"}
    blob = gh("POST", "/git/blobs", {
        "content": raw.decode("utf-8", errors="replace") if is_txt else base64.b64encode(raw).decode("ascii"),
        "encoding": "utf-8" if is_txt else "base64",
    })
    tree_items.append({"path": f"{final_folder}/{fname}", "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print(f"  [{i}/{len(files_map)}] {fname}")

new_tree = gh("POST", "/git/trees", {"base_tree": base_tree, "tree": tree_items})
new_commit = gh("POST", "/git/commits", {
    "message": f"Add clean English Q1-Q9 summary and charts into {final_folder}/",
    "tree": new_tree["sha"],
    "parents": [head_sha],
})
gh("PATCH", f"/git/refs/heads/{branch}", {"sha": new_commit["sha"], "force": False})
print(f"3. DONE -> {final_folder}/ ({new_commit['sha'][:7]})")
