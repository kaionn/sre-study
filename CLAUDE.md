# CLAUDE.md

## これは何か

SRE Daily Study: SRE・インフラを毎日 10 分で学ぶクイズサイト。1 日 1 本（ミニ解説、図 1 枚、クイズ 5 問）を足していく。
画面は `index.html` 1 枚で、問題データ `quizzes.js` を読む。Cloudflare Workers（Worker 名 `sre-study`）で公開する。

## 毎日の流れ（`.github/workflows/daily-quiz.yml`）

毎日 21:47 UTC（06:47 JST）に動く。手動なら `gh workflow run daily-quiz.yml`。job は 3 つ。

1. generate（権限は読み取りだけ）: `scripts/next_day.py` が次に作る日を決めて `.daily-brief.json` に書く。生成役（claude-code-action）が `prompts/daily-quiz.md` に従い、`data/days/day-NNN.json` を 1 ファイルだけ書く。その 1 ファイルだけを次の job へ渡す。
2. publish（main へ push できる）: main を新しく checkout し、`scripts/accept_day.py` が受け取った 1 ファイルを確かめて置く。`scripts/validate_quizzes.py` で全体を検査し、`scripts/build_quizzes.py` で `quizzes.js` を作り直して、main へ push する。
3. deploy: push した時だけ `deploy-site.yml` を呼び、Cloudflare へ載せる。

今日（JST）の日付の日がもうあれば、何も作らずに正常終了する（1 日 1 本）。日が抜けても日番号は詰めて続ける。

## 変える時に守ること

- 生成の job に書き込みの権限を足さない。`contents: write` と `id-token: write` を付けず、action には `github_token: ${{ github.token }}` を渡す（渡さないと action が書き込みできるトークンを自分で取る）。
- 生成役の許可モードは `--permission-mode dontAsk`（許可一覧に無い道具は拒否）のままにする。action は既定で auto（一覧に無い道具を自動で判定して通すモード）を足すので、外すと許可一覧が境界でなくなる。
- サブエージェントを起動する道具（Agent、Task、Workflow）も禁止の一覧に入れてある。dontAsk でも Agent は拒否されず、手元の試しでファイルを書けたため。
- 生成役に Bash と Web の道具（WebSearch、WebFetch）を渡さない。Bash があると `git push` の禁止は言い回しで抜けられる。Web があると、外の文章に操られる入口と、外へ送る出口ができる。
- publish の job は generate の作業ディレクトリを使わない。受け取るのは 1 ファイルだけで、日番号・日付・週次シナリオかどうかは publish の側で決め直す。
- この分け方は `tests/test_workflow.py` が確かめている。ワークフローを変えたらテストも合わせる。検査を外して通す直し方はしない。

## データの決まり

- 正本は `data/days/day-NNN.json`。`quizzes.js` はそこから作る写しで、手で編集しない。日を直したら `python3 scripts/build_quizzes.py` で作り直し、同じ commit に入れる（ずれは CI の `build_quizzes.py --check` が落とす）。
- 画面は問題データを `innerHTML` で差し込む。だから検査は、文字の欄の `<` `>` と、図（SVG）の許可していない要素・属性を落とす。図に使える要素や属性を増やす時は、`scripts/quizlib.py` の許可一覧、`prompts/daily-quiz.md` の決まり、`tests/test_validate.py` を同じ commit でそろえる。HTML として読まれた時に別の意味になる書き方（コメント、CDATA、`title`、`foreignObject`、`style`、`href`）は足さない。
- 図は必須。図の `id` は `ah` で始まる名前だけ（画面の `id` と重なると採点が動かない）。根の `svg` に `transform` は付けられず、`viewBox` は `0 0 幅 高さ` で大きさと縦横比に範囲がある。
- 文字の欄に、`&` で始まる文字参照（`&amp;`、`&copy`、`&#45;` など）は書けない。画面が HTML として読み、別の文字に変わるため。`A & B` や `&&` は書ける。
- 実データの日数を決め打ちしたテストを書かない。日は毎日増える。`tests/test_after_new_day.py` が、1 日足した写しで全部のテストを回して確かめる。
- 7 の倍数の日は週次シナリオで、題名を `週次シナリオ：` で始める。
- Week 1〜4 のテーマは `CURRICULUM.md` の表から機械的に読む。表は 1 週 7 件（7 件目は「週次シナリオ」）で、区切りは前後どちらかに空白がある `/`。
- Day 1〜7 は答えの位置がほぼ 2 番目に偏っているが、そのままにしてある。偏りの検査は Day 8 以降だけに掛かる。

## 手元で確かめる

```sh
python3 -m unittest discover -s tests -t .   # 単体テスト
python3 scripts/validate_quizzes.py          # 問題データの検査
python3 scripts/build_quizzes.py --check     # quizzes.js が正本と一致するか
python3 scripts/next_day.py                  # 次に作る日
```

道具は python3 の標準ライブラリだけ。画面は `index.html` をブラウザで開けば動く。

## デプロイ（`.github/workflows/deploy-site.yml`）

main の先端を checkout し、テストと検査を通してから、`scripts/stage_site.py` が公開する 4 ファイル（`index.html`、`quizzes.js`、`README.md`、`CURRICULUM.md`）だけを `dist/` に写し、`npx wrangler@4 deploy` で載せる。設定は `wrangler.jsonc`。
要る repo secret は `CLOUDFLARE_API_TOKEN` と `CLOUDFLARE_ACCOUNT_ID`。生成には `CLAUDE_CODE_OAUTH_TOKEN`。

デプロイだけが失敗した日は、同じ日に `daily-quiz.yml` を動かし直しても「今日の分はもうある」で止まり、デプロイされない。原因を直してから `gh workflow run deploy-site.yml` で載せ直す。

`redeploy.py` は、この流れを作る前の手動の経路（Grok 側の環境にある専用コマンドが要る）。今は使わない。
