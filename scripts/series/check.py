#!/usr/bin/env python3
"""portfolio/software.md のソフトウェアのカードが、shared/ の写し（series.json）と合っているかを確かめる。標準ライブラリだけで動き、CI が動かす。

    python3 scripts/series/check.py

1. shared/ の写しが、SOURCE の記録どおりで、手で変えられていないこと (sync.py verify)
2. 一覧そのものの検査（series.py の problems_in_data）
3. software.md のカードが、一覧と同じ数・同じ並び順で、名前・リンク・一行の説明が同じであること

カードは手で書く。見出し（「Hayate シリーズ」「フォント」）は問わず、ページの上から順に並べたカードを一覧の順と比べる。
名前はロゴの代わりの文（img の alt、明・暗の 2 つ）、リンクは日本語の URL、一行の説明は日本語の文を比べる。
説明は、折り返しの位置の <wbr> だけを除いて、一字一句同じであること。技術の 1 行（.meta）とロゴの画像は見ない。
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "shared"))

import series  # noqa: E402
import sync  # noqa: E402

PAGE = HERE.parent.parent / "portfolio" / "software.md"
CARD_RE = re.compile(
    r'<a class="software" href="(?P<href>[^"]*)">\s*'
    r'<img class="light-only" src="[^"]*" alt="(?P<light>[^"]*)">\s*'
    r'<img class="dark-only" src="[^"]*" alt="(?P<dark>[^"]*)">\s*'
    r'<span class="summary">(?P<summary>.*?)</span>',
    re.S,
)


def problems_in_page(text: str) -> list[str]:
    items = series.DATA["items"]
    cards = list(CARD_RE.finditer(text))
    out = []
    if text.count('class="software"') != len(cards):
        out.append("形の読めないカードがある（a.software の中が「明るい用の img・暗い用の img・span.summary」の順ではない）")
    if len(cards) != len(items):
        out.append(f"カードが {len(cards)} 枚（一覧は {len(items)} 製品）")
    order = [c["href"] for c in cards]
    want_order = [i["url"] for i in items]
    if len(cards) == len(items) and order != want_order and sorted(order) == sorted(want_order):
        out.append(f"カードの並び順が一覧と違う（カード {order}、一覧 {want_order}）")
    for n, (c, i) in enumerate(zip(cards, items), 1):
        key = i["key"]
        name = series.full_name(i, "ja")
        for kind in ("light", "dark"):
            if c[kind] != name:
                out.append(f"{n} 枚め（{key}）: 名前（{kind} の alt）が {c[kind]!r}、一覧は {name!r}")
        if c["href"] != i["url"]:
            out.append(f"{n} 枚め（{key}）: リンクが {c['href']!r}、一覧は {i['url']!r}")
        summary = c["summary"].replace("<wbr>", "")
        if summary != i["line"]["ja"]:
            out.append(f"{n} 枚め（{key}）: 一行の説明が {summary!r}、一覧は {i['line']['ja']!r}")
    return out


def main() -> int:
    problems = []
    if sync.verify(HERE / "shared") != 0:
        problems.append("shared/ の写しが SOURCE の記録と違う")
    problems += series.problems_in_data()
    problems += problems_in_page(PAGE.read_text(encoding="utf-8"))
    for p in problems:
        print(f"NG {p}")
    print(f"{'NG' if problems else 'OK'}: ソフトウェアのカードの検査、問題 {len(problems)} 件")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
