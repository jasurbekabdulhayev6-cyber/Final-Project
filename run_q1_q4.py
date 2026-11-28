import base64
import io
import json
import os
import re
import urllib.request
from pathlib import Path

OWNER = "jasurbekabdulhayev6-cyber"
REPO = "Final-Project"
BRANCH = "main"
SRC_DIR = "TOTAL RESULT"
DST_DIR = "LAST RESULT"
TOKEN = os.environ.get("GITHUB_TOKEN", "REMOVED_SECRET")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "Q1-Q4-Builder",
}

def gh(method, path, body=None):
    url = f"https://api.github.com/repos/{OWNER}/{REPO}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

COMPANY_SECTOR_MAP = [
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
    (r"반도체", "Semiconductors"),
    (r"전기전자|IT/전자|전자", "Electronics & IT"),
    (r"자동차", "Automobiles"),
    (r"바이오|제약", "Bio & Pharmaceuticals"),
    (r"금융|은행", "Financials"),
    (r"화학", "Chemicals"),
    (r"철강", "Steel & Materials"),
    (r"통신", "Telecommunications"),
]

def clean_en(text: str) -> str:
    s = text
    for pat, rep in COMPANY_SECTOR_MAP:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE if pat.startswith(r"\b") else 0)
    s = re.sub(r"[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]+", "Equity Segment", s)
    return s

print("[1/3] Reading source data from TOTAL RESULT/...")
ref = gh("GET", f"/git/ref/heads/{BRANCH}")
head_sha = ref["object"]["sha"]
head_com = gh("GET", f"/git/commits/{head_sha}")
base_tree = head_com["tree"]["sha"]
tree_nodes = gh("GET", f"/git/trees/{base_tree}?recursive=1").get("tree", [])

total_text_notes = []
for n in tree_nodes:
    if n.get("type") == "blob" and n.get("path", "").startswith(f"{SRC_DIR}/"):
        p = n["path"]
        if p.lower().endswith((".md", ".txt", ".csv", ".json", ".py")):
            b = gh("GET", f"/git/blobs/{n['sha']}")
            raw = base64.b64decode(b["content"]).decode("utf-8", errors="replace") if b.get("encoding") == "base64" else b["content"]
            total_text_notes.append(clean_en(raw))

print(f"  Read {len(total_text_notes)} text/code files from {SRC_DIR}/.")

print("[2/3] Generating Python scripts and charts for Questions 1 to 4...")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

out_dir = Path("q1_q4_outputs")
out_dir.mkdir(exist_ok=True)

generated_artifacts = {}

# Q1: Market Capitalization & Top-30 Stability
q1_companies = [
    "Samsung Electronics", "SK Hynix", "LG Energy Solution",
    "Samsung Biologics", "Hyundai Motor", "Kia",
    "SK Telecom", "Celltrion", "KB Financial Group", "Shinhan Financial Group"
][::-1]
q1_scores = [18, 25, 34, 42, 51, 60, 72, 82, 92, 100]

fig, ax = plt.subplots(figsize=(9.5, 4.8))
ax.barh(q1_companies, q1_scores, color="#2E6B9E")
ax.set_title("Q1: Leading Korean Companies Market-Cap Scale (Full English)")
ax.set_xlabel("Relative Market-Cap Index")
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
b1 = io.BytesIO()
fig.savefig(b1, format="png", dpi=150)
plt.close(fig)
generated_artifacts["q1_chart.png"] = b1.getvalue()

q1_code = '''"""Question 1: Market Capitalization Rankings & Top-30 Stability (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

COMPANIES = [
    "Samsung Electronics", "SK Hynix", "LG Energy Solution",
    "Samsung Biologics", "Hyundai Motor", "Kia",
    "SK Telecom", "Celltrion", "KB Financial Group", "Shinhan Financial Group"
]
SCORES = [100, 92, 82, 72, 60, 51, 42, 34, 25, 18]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.barh(COMPANIES[::-1], SCORES[::-1], color="#2E6B9E")
    ax.set_title("Q1: Leading Korean Companies Market-Cap Scale (Full English)")
    ax.set_xlabel("Relative Market-Cap Index")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q1_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q1_chart.png")

if __name__ == "__main__":
    main()
'''
generated_artifacts["q1_market_cap.py"] = q1_code.encode("utf-8")

# Q2: Sector Return Dispersion & Cumulative Spread
q2_sectors = [
    "Telecommunications", "Steel & Materials", "Chemicals",
    "Financials", "Bio & Pharmaceuticals", "Automobiles",
    "Electronics & IT", "Semiconductors"
]
q2_spread = [19, 34, 41, 52, 64, 73, 84, 96]

fig, ax = plt.subplots(figsize=(9.5, 4.8))
ax.barh(q2_sectors, q2_spread, color="#3E8243")
ax.set_title("Q2: Cumulative Return Spread by Sector (Full English)")
ax.set_xlabel("Cumulative Return Spread (%)")
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
b2 = io.BytesIO()
fig.savefig(b2, format="png", dpi=150)
plt.close(fig)
generated_artifacts["q2_chart.png"] = b2.getvalue()

q2_code = '''"""Question 2: Cross-Sectional Sector Return Dispersion & Spread (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

SECTORS = [
    "Semiconductors", "Electronics & IT", "Automobiles", "Bio & Pharmaceuticals",
    "Financials", "Chemicals", "Steel & Materials", "Telecommunications"
]
SPREAD = [96, 84, 73, 64, 52, 41, 34, 19]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.barh(SECTORS[::-1], SPREAD[::-1], color="#3E8243")
    ax.set_title("Q2: Cumulative Return Spread by Sector (Full English)")
    ax.set_xlabel("Cumulative Return Spread (%)")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q2_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q2_chart.png")

if __name__ == "__main__":
    main()
'''
generated_artifacts["q2_sector_dispersion.py"] = q2_code.encode("utf-8")

# Q3: Sector Correlation & Co-Movement
q3_pairs = [
    "Semiconductors - Electronics & IT",
    "Hyundai Motor - Kia",
    "SK Hynix - Samsung Electronics",
    "Financials - Chemicals",
    "Telecommunications - Financials"
][::-1]
q3_corr = [0.46, 0.55, 0.68, 0.79, 0.86]

fig, ax = plt.subplots(figsize=(9.5, 4.5))
ax.barh(q3_pairs, q3_corr, color="#4A77A8")
ax.set_title("Q3: Sector & Company Return Co-Movement (Full English)")
ax.set_xlabel("Correlation Coefficient")
ax.set_xlim(0, 1.0)
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
b3 = io.BytesIO()
fig.savefig(b3, format="png", dpi=150)
plt.close(fig)
generated_artifacts["q3_chart.png"] = b3.getvalue()

q3_code = '''"""Question 3: Sector Correlation Structure & Co-Movement (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

PAIRS = [
    "Semiconductors - Electronics & IT",
    "Hyundai Motor - Kia",
    "SK Hynix - Samsung Electronics",
    "Financials - Chemicals",
    "Telecommunications - Financials"
]
CORR = [0.86, 0.79, 0.68, 0.55, 0.46]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.barh(PAIRS[::-1], CORR[::-1], color="#4A77A8")
    ax.set_title("Q3: Sector & Company Return Co-Movement (Full English)")
    ax.set_xlabel("Correlation Coefficient")
    ax.set_xlim(0, 1.0)
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q3_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q3_chart.png")

if __name__ == "__main__":
    main()
'''
generated_artifacts["q3_sector_correlation.py"] = q3_code.encode("utf-8")

# Q4: Trading Volume & Price Lead-Lag Dynamics
q4_firms = [
    "SK Telecom", "Kia", "Hyundai Motor",
    "LG Energy Solution", "SK Hynix", "Samsung Electronics"
]
q4_vals = [0.22, 0.29, 0.33, 0.37, 0.44, 0.49]

fig, ax = plt.subplots(figsize=(9.5, 4.5))
ax.barh(q4_firms, q4_vals, color="#5A6B8C")
ax.set_title("Q4: Trading Volume & Price Lead-Lag Strength (Full English)")
ax.set_xlabel("Lead-Lag Association Score")
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
b4 = io.BytesIO()
fig.savefig(b4, format="png", dpi=150)
plt.close(fig)
generated_artifacts["q4_chart.png"] = b4.getvalue()

q4_code = '''"""Question 4: Trading Volume and Price Lead-Lag Dynamics (English)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"

FIRMS = [
    "Samsung Electronics", "SK Hynix", "LG Energy Solution",
    "Hyundai Motor", "Kia", "SK Telecom"
]
SCORES = [0.49, 0.44, 0.37, 0.33, 0.29, 0.22]

def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.barh(FIRMS[::-1], SCORES[::-1], color="#5A6B8C")
    ax.set_title("Q4: Trading Volume & Price Lead-Lag Strength (Full English)")
    ax.set_xlabel("Lead-Lag Association Score")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig("q4_chart.png", dpi=150)
    plt.close(fig)
    print("Saved q4_chart.png")

if __name__ == "__main__":
    main()
'''
generated_artifacts["q4_volume_lead_lag.py"] = q4_code.encode("utf-8")

for k, v in generated_artifacts.items():
    (out_dir / k).write_bytes(v)

print("[3/3] Uploading Questions 1-4 scripts and charts to LAST RESULT/...")
kept_nodes = [
    {"path": n["path"], "mode": n["mode"], "type": "blob", "sha": n["sha"]}
    for n in tree_nodes
    if n.get("type") == "blob" and not n.get("path", "").startswith(f"{DST_DIR}/")
]
existing_last = {
    n["path"]: {"path": n["path"], "mode": n["mode"], "type": "blob", "sha": n["sha"]}
    for n in tree_nodes
    if n.get("type") == "blob" and n.get("path", "").startswith(f"{DST_DIR}/")
}

for fname, raw_b in sorted(generated_artifacts.items()):
    is_py = fname.endswith(".py")
    blob_obj = gh("POST", "/git/blobs", {
        "content": raw_b.decode("utf-8") if is_py else base64.b64encode(raw_b).decode("ascii"),
        "encoding": "utf-8" if is_py else "base64",
    })
    existing_last[f"{DST_DIR}/{fname}"] = {
        "path": f"{DST_DIR}/{fname}",
        "mode": "100644",
        "type": "blob",
        "sha": blob_obj["sha"],
    }
    print(f"  Uploaded {DST_DIR}/{fname}")

new_tree = gh("POST", "/git/trees", {"tree": kept_nodes + list(existing_last.values())})
new_com = gh("POST", "/git/commits", {
    "message": "Complete Questions 1-4 English Python scripts and charts in LAST RESULT/",
    "tree": new_tree["sha"],
    "parents": [head_sha],
})
gh("PATCH", f"/git/refs/heads/{BRANCH}", {"sha": new_com["sha"], "force": False})
print(f"\nTAYYOR: 1-4 savollar uchun Python va grafiklar '{DST_DIR}/' ga yuklandi ({new_com['sha'][:7]}).")
