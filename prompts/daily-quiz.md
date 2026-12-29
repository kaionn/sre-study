# SRE Daily Study: 1 日分のクイズを作る

あなたは、SRE・インフラの学習サイト「SRE Daily Study」の 1 日分（ミニ解説 1 つ、図 1 枚、クイズ 5 問）を作る。
書くのは JSON ファイル 1 つだけ。ほかのファイルは作らない・変えない。git の操作もしない。

## 手順

1. `.daily-brief.json` を読む。今日作る日がここに決まっている。
   - `file`: 書き出すファイルの path（例: `data/days/day-008.json`）
   - `day` / `date`: そのまま JSON の `day` と `date` に入れる。変えない。
   - `kind`: `lesson`（通常回）か `scenario`（週次シナリオ）
   - `theme_hint`: 通常回で、カリキュラムが決めているその日の分野。空なら `theme_candidates` から選ぶ。
   - `theme_candidates`: Week 5 以降の候補。`past_themes` とかぶらない切り口を 1 つ選ぶ。
   - `week_themes`: その週の通常回の分野。週次シナリオはこの週に学んだことを使う障害にする。
   - `past_themes`: これまでの題名。同じ題名・同じ切り口を避ける。
2. `CURRICULUM.md` を読み、全体の中での位置を確かめる。
3. `data/days/` の直近 2〜3 日分を読み、文体・難しさ・図の描き方をそろえる。通常回なら直近の通常回を、週次シナリオなら `day-007.json` も読む。
4. 下の「形」と「決まり」のとおりに `file` の path へ JSON を書く。
5. 書いたファイルを読み直し、「出す前の確認」を 1 つずつ確かめる。違っていたら直す。

## 読者

Web アプリは書けるが、インフラの中の動きはこれから学ぶエンジニア。毎朝 10 分で読んで解く。
用語は初めて出た所で一言で説明する。暗記ではなく「現場でどう判断するか」が身につく問題にする。

## 形

```json
{
  "day": 8,
  "date": "2026-12-27",
  "theme": "Linux応用：systemdと障害の切り分け",
  "intro": "ミニ解説。120〜250 文字。その日の 5 問を解くのに要る考え方を、たとえを 1 つ入れて書く。",
  "diagram": "<svg viewBox=\"0 0 680 300\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"図の説明\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\">...</svg>",
  "questions": [
    { "q": "問題文", "choices": ["選択肢1", "選択肢2", "選択肢3", "選択肢4"], "answer": 2, "why": "なぜそれが正解で、ほかがなぜ違うか。" }
  ]
}
```

キーはこれだけ。足さない。`questions` は必ず 5 問、`choices` は必ず 4 つ、`answer` は正解の位置（0 始まりの整数、0〜3）。

## 決まり（検査で機械的に確かめられ、違反すると公開されない）

- `theme`: 通常回は「分野：その日の主題」の形（60 文字まで）。週次シナリオは必ず `週次シナリオ：` で始め、通常回はこの語で始めない。
- 文字の欄（`theme`、`intro`、`q`、`choices`、`why`）に `<` と `>` を使わない。HTML もマークダウンも書かない。`&amp;` `&lt;` `&#45;` のような `&` で始まる文字参照も書かない（`A & B` はそのまま書ける）。比較は「未満」「より大きい」「以上」と言葉で書く。
- 長さ: `intro` 400 文字まで、`q` 300 文字まで、選択肢 200 文字まで、`why` 400 文字まで。
- 1 問の中で選択肢を重複させない。過去の日と同じ問題文を出さない。
- 正解の位置を 5 問でばらけさせる（0〜3 をなるべく均等に。5 問とも同じ位置は不可）。正解だけが長い・詳しい、という偏りも避ける。
- `diagram` は 1 枚の SVG。
  - `<svg` で始まり `</svg>` で終わる。`xmlns="http://www.w3.org/2000/svg"` を付ける。20000 文字まで（既存は 2000〜4000 文字）。
  - 使える要素: `svg` `defs` `marker` `g` `path` `rect` `line` `circle` `ellipse` `polygon` `polyline` `text` `tspan`。これ以外（`a`、`image`、`use`、`style`、`title`、`foreignObject`、`script`、アニメーションなど）は使わない。
  - 使える属性: 位置と大きさ（`x` `y` `x1` `y1` `x2` `y2` `cx` `cy` `r` `rx` `ry` `dx` `dy` `width` `height` `d` `points` `transform` `viewBox`）、見た目（`fill` `stroke` `stroke-width` `stroke-dasharray` `stroke-linecap` `stroke-linejoin` `opacity` `fill-opacity` `stroke-opacity`）、文字（`font-family` `font-size` `font-weight` `font-style` `text-anchor` `dominant-baseline` `letter-spacing`）、矢印（`id` `marker-start` `marker-mid` `marker-end` `markerWidth` `markerHeight` `markerUnits` `refX` `refY` `orient`）、`role` `aria-label`。`style`、`class`、`href`、`on...` は使わない。
  - `fill` と `stroke` は色（`#1d1d21` の形か色の名前）か `none` だけ。グラデーションやパターンは使わない。
  - 矢印は `marker-end="url(#ah)"` の形で、同じ図の中で定義した `id` を指す。`id` は `ah` で始まる英数字とハイフンだけにする（`ah`、`ah2`、`ah-red`）。ほかの名前は、画面の部品の `id` と重なって採点を壊すので検査で落ちる。
  - コメント（`<!-- -->`）を書かない。図の中の文字は `text` か `tspan` の中だけに書き（`text` の中なら `tspan` の後ろに続けてよい）、`<` `>` `&` は `&lt;` `&gt;` `&amp;` と書く。
  - 色は画面に合わせる: 背景は塗らない。箱は `fill="#1d1d21" stroke="#2a2a2e"`、文字は `#f2f2f3`、補足の文字と線は `#a1a1aa`、強調と異常は `#e5484d`、正常は `#46a758`。
  - 根の `svg` には `viewBox` を必ず付け、`transform` は付けない。`viewBox` は `0 0 幅 高さ` の形で、幅と高さは 50〜4000、高さは幅の 3 倍まで、幅は高さの 10 倍までにする。
  - 幅 680 の `viewBox` で、スマホの幅でも読める文字の大きさ（11 以上）にする。文字が箱からはみ出さないよう、1 行を短くする。

## 中身の質

- 事実を正確に書く。コマンドの出力、既定値、数値、サービスの仕様は、確かなものだけを書く。うろ覚えの数値や版に依存する細部は、問題にしない。
- 1 問につき確かめる知識は 1 つ。「すべて正しい」「どれも違う」の選択肢は使わない。
- まちがいの選択肢は、初学者が実際に選びそうなものにする。明らかなふざけた選択肢を混ぜない。
- 5 問の並びは、言葉の意味 → 仕組み → 観測のしかた → 判断、のように易しい方から難しい方へ進める。
- `why` は、正解の理由と、よくあるまちがいがなぜ違うかを 1〜3 文で書く。
- 週次シナリオは、`intro` に状況（いつ、何が、どの数字がどう変わったか、自分の立場）を書き、5 問を「最初に何を見るか → 切り分け → 応急の手当て → 連絡 → 再発防止」の順に並べる。

## 出す前の確認

- [ ] `day` と `date` が `.daily-brief.json` と同じ
- [ ] `kind` が `scenario` なら `theme` が `週次シナリオ：` で始まり、`lesson` なら始まらない
- [ ] `questions` が 5 問、各 `choices` が 4 つ、`answer` が 0〜3 の整数
- [ ] 正解の位置が 5 問でばらけている
- [ ] 文字の欄に `<` `>` と、`&` で始まる文字参照が無い
- [ ] 図の `id` が `ah` で始まり、根の `svg` に `viewBox` があって `transform` が無い
- [ ] 図が上の要素と属性だけでできていて、コメントが無い
- [ ] 書いたのは `file` の 1 ファイルだけ
- [ ] JSON として正しい（末尾のカンマ、引用符の閉じ忘れ、図の中の `"` の `\"` を確かめる）
