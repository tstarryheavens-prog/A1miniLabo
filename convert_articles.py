#!/usr/bin/env python3
"""Convert articles/vol1-5.md into EmDash seed format and update seed/seed.json.

- Replaces content.posts with 5 posts built from the Markdown articles.
- Replaces the about page body/title.
- Leaves settings / collections / taxonomies / bylines / meta untouched.
"""
import json
import re
from pathlib import Path

BASE = Path(__file__).parent
SEED_PATH = BASE / "seed" / "seed.json"

_key_counter = 0
_link_counter = 0


def next_key():
    global _key_counter
    k = f"k{_key_counter}"
    _key_counter += 1
    return k


def parse_inline(text):
    """Split text into spans, converting [label](url) into link-marked spans."""
    global _link_counter
    spans = []
    mark_defs = []
    pos = 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", text):
        if m.start() > pos:
            spans.append({"_type": "span", "text": text[pos:m.start()], "_key": next_key()})
        _link_counter += 1
        link_key = f"lnk{_link_counter}"
        mark_defs.append({"_key": link_key, "_type": "link", "href": m.group(2)})
        spans.append(
            {"_type": "span", "text": m.group(1), "marks": [link_key], "_key": next_key()}
        )
        pos = m.end()
    if pos < len(text):
        spans.append({"_type": "span", "text": text[pos:], "_key": next_key()})
    if not spans:
        spans.append({"_type": "span", "text": "", "_key": next_key()})
    return spans, mark_defs


def make_block(text, style="normal", list_item=None):
    spans, mark_defs = parse_inline(text)
    block = {"_type": "block", "style": style, "children": spans, "_key": next_key()}
    if mark_defs:
        block["markDefs"] = mark_defs
    if list_item:
        block["listItem"] = list_item
        block["level"] = 1
    return block


def md_to_portable_text(md: str):
    blocks = []
    lines = md.splitlines()
    i = 0
    first_heading_skipped = False
    while i < len(lines):
        line = lines[i].rstrip()
        i += 1
        if not line.strip():
            continue
        if line.startswith("# ") and not first_heading_skipped:
            first_heading_skipped = True
            continue
        if line.startswith("### "):
            blocks.append(make_block(line[4:].strip(), style="h3"))
            continue
        if line.startswith("## "):
            blocks.append(make_block(line[3:].strip(), style="h2"))
            continue
        if line.startswith("|"):
            # Markdown table -> one bullet per data row
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4 or cells[0] in ("順位",) or set(cells[0]) <= set("-: "):
                continue
            rank, model, site, score = cells[0], cells[1], cells[2], cells[3]
            text = f"{rank}位：{model}（{site}）― {score}点"
            blocks.append(make_block(text, list_item="bullet"))
            continue
        if line.startswith("- "):
            blocks.append(make_block(line[2:].strip(), list_item="bullet"))
            continue
        blocks.append(make_block(line.strip()))
    return blocks


POSTS = [
    {
        "n": 1,
        "file": "vol1.md",
        "title": "今日の5選 第1号（2026年11月29日）― 収納",
        "excerpt": "記念すべき第1号のテーマは「収納」。世界標準のモジュール収納Gridfinityと、A1 mini専用設計の収納スタンドV3を筆頭に、180mmに収まる収納モデル5件を採点しました。",
        "tags": ["a1-mini", "storage", "desk"],
    },
    {
        "n": 2,
        "file": "vol2.md",
        "title": "今日の5選 第2号（2026年11月29日）― キッチンとケーブル周り",
        "excerpt": "夕刊の第2号は「キッチンとケーブル周り」。レビュー4,451件のA1 mini専用ハンドルや、16分で造形できるケーブルクリップなど、実績ある定番5件を紹介します。",
        "tags": ["a1-mini", "kitchen", "printer-parts"],
    },
    {
        "n": 3,
        "file": "vol3.md",
        "title": "今日の5選 第3号（2026年11月30日）― デスク周りとプリンター本体パーツ",
        "excerpt": "第3号はデスク周りとプリンター本体パーツ。レビュー28,321件のプープバケツや、A1 miniのデッドスペースを収納に変えるオーガナイザーなど5件を採点しました。",
        "tags": ["a1-mini", "desk", "printer-parts"],
    },
    {
        "n": 4,
        "file": "vol4.md",
        "title": "今日の5選 第4号（2026年11月30日）― フィラメント周りの便利グッズ",
        "excerpt": "夕刊の第4号はフィラメント周りの便利グッズ。ダウンロード10万件超のフィラメントクリップと、レビュー16,508件の除湿剤コンテナを中心に定番5件を紹介します。",
        "tags": ["a1-mini", "filament", "printer-parts"],
    },
    {
        "n": 5,
        "file": "vol5.md",
        "title": "今日の5選 第5号（2026年12月1日）― スプール乾燥ボックスと壁掛け収納",
        "excerpt": "第5号はフィラメント保管の総仕上げ。シリアル容器流用のドライボックスと、レビュー4,552件のハニカム壁掛け棚など、乾燥ボックスと壁掛け収納の5件です。",
        "tags": ["a1-mini", "filament", "storage"],
    },
]

ABOUT_MD = """# このサイトについて

このサイトは、Bambu Lab A1 miniで作れる実用的な3Dプリントモデルを紹介するメディアです。モデル共有サイトはMakerWorldに限らず、Printablesなど世界中のサイトを横断して探し、「本当に使える」モデルだけを選んで紹介しています。

連載「今日の5選」は、毎日2回（朝刊・夕刊）更新しています。毎回テーマを決めて候補を集め、独自の基準で採点し、得点の高い5件をランキング形式でお届けします。A1 miniは造形サイズが180×180×180mmと小さく制約を受けやすい機種だからこそ、その制約の中でこそ輝くモデルや、A1 mini専用に設計されたモデルに光を当てるのが、このシリーズの狙いです。

## 採点基準

採点は100点満点で、5つの観点から評価しています。

- 実用性（30点）：日常の困りごとをどれだけ解決するか
- A1 mini適合（25点）：180mmに収まるか、1プレートで完結するか
- 造形しやすさ（20点）：サポート不要か、造形時間、失敗しにくさ
- 人気・実績（15点）：ダウンロード数、評価件数、メイク数
- 拡張性（10点）：組み合わせや応用の広がり

記事中の数値は、各モデルの公開ページに掲載された情報に基づいています。

## 運営について

選定・採点・執筆はマルが行っています。掲載したモデルは記録し、同じモデルの重複掲載を避けています。
"""


def main():
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))

    posts = []
    for meta in POSTS:
        md = (BASE / "articles" / meta["file"]).read_text(encoding="utf-8")
        content = md_to_portable_text(md)
        posts.append(
            {
                "id": f"vol-{meta['n']}",
                "slug": f"daily-picks-vol{meta['n']}",
                "status": "published",
                "data": {
                    "title": meta["title"],
                    "excerpt": meta["excerpt"],
                    "content": content,
                },
                "bylines": [{"byline": "byline-maru"}],
                "taxonomies": {"category": ["daily-picks"], "tag": meta["tags"]},
            }
        )
    seed["content"]["posts"] = posts

    for page in seed["content"]["pages"]:
        if page.get("slug") == "about":
            page["data"]["title"] = "このサイトについて"
            page["data"]["content"] = md_to_portable_text(ABOUT_MD)

    SEED_PATH.write_text(
        json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Verify
    check = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    assert len(check["content"]["posts"]) == 5, "posts must be 5"
    keys = []

    def collect(o):
        if isinstance(o, dict):
            if "_key" in o:
                keys.append(o["_key"])
            for v in o.values():
                collect(v)
        elif isinstance(o, list):
            for v in o:
                collect(v)

    collect(check["content"])
    assert len(keys) == len(set(keys)), "duplicate _key found"
    for p in check["content"]["posts"]:
        n_chars = sum(
            len(span.get("text", ""))
            for b in p["data"]["content"]
            for span in b.get("children", [])
        )
        print(f"{p['id']}: blocks={len(p['data']['content'])} chars={n_chars} title={p['data']['title']}")
    about = [pg for pg in check["content"]["pages"] if pg["slug"] == "about"][0]
    print(f"about: title={about['data']['title']} blocks={len(about['data']['content'])}")
    print(f"total _key count: {len(keys)} (all unique)")
    print("seed.json OK")


if __name__ == "__main__":
    main()
