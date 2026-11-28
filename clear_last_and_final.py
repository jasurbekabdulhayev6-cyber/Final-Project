import json
import urllib.request

OWNER = "jasurbekabdulhayev6-cyber"
REPO = "Final-Project"
BRANCH = "main"
TARGETS = ("LAST RESULT/", "FINAL RESULT/")
TOKEN = "REMOVED_SECRET"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "Clear-Last-And-Final-Result",
}

def gh(method, path, body=None):
    url = f"https://api.github.com/repos/{OWNER}/{REPO}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

ref = gh("GET", f"/git/ref/heads/{BRANCH}")
head_sha = ref["object"]["sha"]
head_com = gh("GET", f"/git/commits/{head_sha}")
base_tree_sha = head_com["tree"]["sha"]

full_tree = gh("GET", f"/git/trees/{base_tree_sha}?recursive=1")
kept = []
removed_last = 0
removed_final = 0

for item in full_tree.get("tree", []):
    if item.get("type") != "blob":
        continue
    p = item.get("path", "")
    if p.startswith("LAST RESULT/"):
        removed_last += 1
    elif p.startswith("FINAL RESULT/"):
        removed_final += 1
    else:
        kept.append({
            "path": p,
            "mode": item["mode"],
            "type": "blob",
            "sha": item["sha"],
        })

total_removed = removed_last + removed_final
if total_removed == 0:
    print("'LAST RESULT/' va 'FINAL RESULT/' ichida o'chirishga fayl topilmadi.")
else:
    new_tree = gh("POST", "/git/trees", {"tree": kept})
    new_com = gh("POST", "/git/commits", {
        "message": f"Remove all files inside LAST RESULT/ ({removed_last}) and FINAL RESULT/ ({removed_final})",
        "tree": new_tree["sha"],
        "parents": [head_sha],
    })
    gh("PATCH", f"/git/refs/heads/{BRANCH}", {"sha": new_com["sha"], "force": False})
    print(
        f"TOZALANDI: 'LAST RESULT/' dan {removed_last} ta fayl va "
        f"'FINAL RESULT/' dan {removed_final} ta fayl o'chirildi "
        f"(jami {total_removed} ta fayl, commit {new_com['sha'][:7]})."
    )
