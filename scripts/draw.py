#!/usr/bin/env python3
"""TrueJPEG 提示词抽卡：抽一套，人物段只换身份句为指定角色，其余原样。
用法: draw.py [--name 角色名] [--scene Window] [--id 1627] [--seed N] [--all-tags]
默认只抽 Portrait 真人写真，避开已抽过的（history.json），抽完记入历史。
输出 JSON: id/title/scene/thumb/url/prompt_original/prompt_character
"""
import argparse, json, random, re, sys, urllib.request
from pathlib import Path

BASE = "https://truejpeg.com"
HERE = Path(__file__).parent
HISTORY = HERE / "history.json"
ORIGINAL_PHRASE = "一名明确成年的二十多岁年轻亚洲女性"
def identity_phrase(name):
    return f"{name}本人，第一张图是她的头像原图，生成图必须是头像里同一个人、同一张脸"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="小琦", help="角色名，默认小琦")
    ap.add_argument("--scene", help="场景词，如 Window/Hotel/Sofa/Mirror/Bedroom/Street/Car/Balcony/Terrace/Floor")
    ap.add_argument("--id", help="指定编号，不抽卡直接取")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--all-tags", action="store_true", help="含动漫等全部标签")
    ap.add_argument("--no-record", action="store_true", help="不记入历史")
    a = ap.parse_args()

    index = fetch(f"{BASE}/api/gallery/v1/index")
    pool = [x for x in index if x.get("hasPrompt")]
    if not a.all_tags:
        pool = [x for x in pool if "Portrait" in x.get("tags", [])]
    if a.scene:
        pool = [x for x in pool if x["title"].lower().startswith(a.scene.lower())]
    if a.id:
        pool = [x for x in index if str(x["id"]) == str(a.id)]
    if not pool:
        print(json.dumps({"error": "pool empty"}, ensure_ascii=False)); sys.exit(1)

    hist = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    fresh = [x for x in pool if str(x["id"]) not in hist] or pool
    rng = random.Random(a.seed)
    card = fresh[0] if a.id else rng.choice(fresh)

    work = fetch(f"{BASE}/api/gallery/v1/work/{card['id']}")
    prompt = work.get("zh", "")
    # 人物段也用原版，只把「一名明确成年的二十多岁年轻亚洲女性」
    # 替换成角色定脸句，其余人物描述与全部段落原样、顺序不变
    paras = re.split(r"\n\s*\n", prompt)
    out, done = [], False
    for q in paras:
        if q.strip().startswith("人物：") and not done:
            if ORIGINAL_PHRASE in q:
                q = q.replace(ORIGINAL_PHRASE, identity_phrase(a.name), 1)
            else:
                q = q.replace("人物：", f"人物：{identity_phrase(a.name)}，", 1)
            done = True
        out.append(q)
    paras = out
    if not done:
        paras.insert(0, f"人物：{identity_phrase(a.name)}。")
    prompt_xq = "\n\n".join(paras)

    if not a.no_record and str(card["id"]) not in hist:
        hist.append(str(card["id"]))
        HISTORY.write_text(json.dumps(hist, ensure_ascii=False, indent=1))

    print(json.dumps({
        "id": card["id"], "title": card["title"],
        "scene": card["title"].split()[0], "tags": card.get("tags"),
        "thumb": f"{BASE}/{card['thumb']}", "image": f"{BASE}/{card['image']}",
        "url": f"{BASE}/w/{card['id']}", "pool_size": len(pool),
        "prompt_original": prompt, "prompt_character": prompt_xq,
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
