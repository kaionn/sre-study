# sre-study に毎日の「生成 → 検査 → デプロイ」を足す

## 背景

README は「毎朝、その日のテーマのミニ解説とクイズ5問が追加される」と書いているが（`README.md:5`）、GitHub Actions のワークフローが 1 本も無く、問題データは Day 7（2026-12-15）で止まっている（`quizzes.js`）。更新は手動の `redeploy.py` だけで、Grok 側の環境にしかない専用コマンドに依存している（`redeploy.py:79`）。姉妹サイト tech-learning-daily の毎日のワークフローと同じ形（生成は claude-code-action、反映とデプロイはワークフロー）で毎日の流れを作る。Linear: KAI-91。

## 受け入れ条件

- [AC1] 問題データの検査が、今ある 7 日分を通す
  - cmd: `python3 scripts/validate_quizzes.py`
  - expect: exit 0
- [AC2] 検査が、答えの番号が範囲外の日を落とす
  - cmd: `python3 scripts/validate_quizzes.py --days-dir tests/fixtures/bad-answer`
  - expect: exit 1
- [AC3] `quizzes.js` が `data/days/*.json` から作った内容と一致する
  - cmd: `python3 scripts/build_quizzes.py --check`
  - expect: exit 0
- [AC4] 次に作る日が Day 8・通常回・Week 2 の 1 つ目のテーマになる
  - cmd: `python3 scripts/next_day.py --today 2026-12-27 | python3 -c "import json,sys; b=json.load(sys.stdin); assert b['day']==8 and b['kind']=='lesson' and 'Linux応用' in b['theme_hint'], b"`
  - expect: exit 0
- [AC5] 検査・組み立て・次の日の決定の単体テストが通る
  - cmd: `python3 -m unittest discover -s tests -t .`
  - expect: exit 0
- [AC6] 毎日のワークフローで、生成の job が読み取り権限だけを持ち、生成役に Bash を渡さず、main への push とデプロイが別の job になっている
  - cmd: `python3 -m unittest tests.test_workflow`
  - expect: exit 0
- [AC8] 検査が、図に svg 以外の要素や javascript の参照を混ぜた日を落とす
  - cmd: `python3 scripts/validate_quizzes.py --days-dir tests/fixtures/bad-diagram`
  - expect: exit 1
- [AC7] 画面が読む `QUIZZES` の中身が、移行の前後で変わらない
  - cmd: `node -e 'const cp=require("child_process"),fs=require("fs");const ev=s=>JSON.stringify(new Function(s+";return QUIZZES")());const a=ev(cp.execSync("git show origin/main:quizzes.js",{maxBuffer:1e8}).toString());const b=ev(fs.readFileSync("quizzes.js","utf8"));process.exit(a===b?0:1)'`
  - expect: exit 0
  - pre: pass

## 設計メモ

- 生成役（claude-code-action）が書くのは、日ごとの JSON を置くディレクトリの下の、その日の 1 ファイルだけにする。44KB の `quizzes.js` を LLM に直接編集させると、既存の日を壊しても気づけないため。
- 正本: 正本は `data/days/*.json`、写しは `quizzes.js`。`scripts/build_quizzes.py` が正本から写しを決まった形で作り、`--check` がずれを見る [AC3]。既存 7 日分は中身を変えずに正本へ移す [AC7]。
- 次に作る日は `scripts/next_day.py` が決める。日番号は最後の日 + 1、日付は JST の今日、7 の倍数の日は週次シナリオ。Week 1〜4 のテーマは `CURRICULUM.md` の表から読み（区切りは前後どちらかに空白がある `/` だけ。「CI/CD」は割らない。4 週とも 7 件になることをテストで固定する）、Week 5 以降はフェーズの箇条書きを候補として渡して生成役に選ばせる。今日の日付の日がもうあれば何も作らず正常終了する（同じ日付が 2 つあると画面の「今日のクイズ」に片方しか出ないため）。
- 検査 `scripts/validate_quizzes.py` は、形（キーと型）、日番号の連続、日付の昇順、5 問・4 択、答えが 0〜3、選択肢の重複、問題文の全体での重複、週次シナリオの題名、文字の欄に `<` `>` が無いこと、図が許可した形だけでできていることを見る。図は XML として解析し、根が svg 1 つで後ろに何も続かないこと、要素と属性が許可一覧（既存 7 枚が使う svg・defs・marker・path・rect・text と、線・円などの基本図形）に入ること、href を持たないことを確かめる。解析の前に、生の文字列に `<!`（コメント・CDATA・DOCTYPE）、`<?`（処理命令）、名前空間の接頭辞が無いことも確かめる。画面は HTML として読むので、XML では無視されるコメントの中身が HTML では生きるため。属性の値は、色の欄が色か none、矢印の欄が図の中の id を指す url(#id) の完全一致、それ以外の欄は url とバックスラッシュを含まないこととする。禁止の列挙ではなく許可の列挙にする。画面は `innerHTML` で差し込むので（`index.html:79`）、生成物の HTML 混入をここで止める。
- 一致判定: 図を信頼する根拠は、XML の解析結果が許可一覧に収まること。要素名と属性名は名前空間を外した名前の完全一致で比べ、可変なのは属性の値だけ。大文字小文字や名前空間の接頭辞で似せた名前、解析できない文字列、svg の後ろに続く別の要素は落とす。
- 答えの位置の偏り（5 問とも同じ番号）は Day 8 以降だけ落とす。既存 7 日分はほぼ全問が 2 番目だが、中身は変えない方針なので対象外にする。
- 毎日のワークフローは 3 つの job に分ける。生成の job は `contents: read` で、checkout に認証情報を残さず、生成役には Read・Write・Glob・Grep だけを渡す（Bash と Web の道具は渡さない）。Web を渡さないのは、外から読んだ文章に操られる入口と、外へ送る出口の両方を無くすため。基礎の問題作りに検索は要らない。action には job の `GITHUB_TOKEN` を明示して渡し、`id-token` の権限は付けない（渡さないと action が書き込みできるトークンを自分で取るため）。成果物として次の job へ渡すのは、期待した 1 ファイルだけにする。
- 反映の job は main を新しく checkout し、受け取った 1 ファイルを `scripts/accept_day.py` で受け入れ、main にある検査と組み立てのスクリプトで確かめてから push する。受け入れでは、次の日の決定を反映の job の側でやり直し、ファイル名・日番号・日付・週次シナリオかどうかが一致する 1 ファイルだけを置く（生成の job の出力は信用しない。先の日付の日が入ると、翌日から昇順の検査で毎日止まるため）。検査は Anthropic のトークンの形の文字列も落とす。生成の job の作業ディレクトリは引き継がないので、生成役がスクリプトや git の中身を書き換えても反映の job には届かない。検査で落ちた内容は main に入らない。
- デプロイの job は、反映の job が push した時だけ、デプロイ用のワークフローを `workflow_call` で呼ぶ。`GITHUB_TOKEN` の push はほかのワークフローを起動しないため。デプロイ用のワークフローは main の先端を checkout し、Cloudflare の secret 2 つは呼ぶ側から明示して渡す。手で main に push した時は、同じワークフローが push をきっかけに動く。
- 許可層: main への push は反映の job の `GITHUB_TOKEN`（`contents: write`）だけが行い、生成の job は書き込み権限を持たない [AC6]。Cloudflare への書き込みは `CLOUDFLARE_API_TOKEN` を持つデプロイの job だけが行う。
- デプロイは wrangler の Workers Static Assets で、今と同じ Worker 名 `sre-study` に 4 ファイル（`index.html`、`quizzes.js`、`README.md`、`CURRICULUM.md`）を載せる。secret と Cloudflare 側の設定は Kaion が行い、手順は PR の説明に書く。この PR では本番へデプロイしない。
- fixture: tests の fixtures の下に壊れた日のデータ（答えの範囲外、図への混入）を置き、検査の終了コード 1 を確かめる。必要な道具は python3 の標準ライブラリだけ。
- 文書: `README.md` の構成と更新の流れ、`CLAUDE.md`（新規）に流れと決まりを書く。
- 捨てた案: `redeploy.py` を CI から呼ぶ案。Grok 環境の専用コマンドに依存していて runner で動かない。ファイルは消さず、古い手動の経路として README に書く。
- 捨てた案: 同じ日の再実行で 2 本目を足す案（姉妹サイトの「おかわり」）。クイズは日付で 1 日 1 本を出す画面なので合わない。

## 触る file

- `quizzes.js`
- `README.md`
- `data/days/day-001.json` (new)
- `data/days/day-002.json` (new)
- `data/days/day-003.json` (new)
- `data/days/day-004.json` (new)
- `data/days/day-005.json` (new)
- `data/days/day-006.json` (new)
- `data/days/day-007.json` (new)
- `scripts/quizlib.py` (new)
- `scripts/validate_quizzes.py` (new)
- `scripts/build_quizzes.py` (new)
- `scripts/next_day.py` (new)
- `scripts/stage_site.py` (new)
- `scripts/accept_day.py` (new)
- `tests/test_accept.py` (new)
- `tests/test_validate.py` (new)
- `tests/test_build.py` (new)
- `tests/test_next_day.py` (new)
- `tests/fixtures/bad-answer/day-001.json` (new)
- `tests/fixtures/bad-diagram/day-001.json` (new)
- `tests/test_workflow.py` (new)
- `prompts/daily-quiz.md` (new)
- `.github/workflows/daily-quiz.yml` (new)
- `.github/workflows/deploy-site.yml` (new)
- `.github/workflows/validate.yml` (new)
- `wrangler.jsonc` (new)
- `.gitignore` (new)
- `CLAUDE.md` (new)

## 指摘台帳

- [A1] high adopt: 毎日の push からデプロイを起動する経路が plan に無い / 姉妹サイトのワークフローの冒頭コメントで、GITHUB_TOKEN の push がほかのワークフローを起動しないことを確認した #workflow-trigger
- [A2] high adopt: 生成役に Bash を渡すと git push の前方一致の禁止が権限の境界にならない / 生成の job を読み取り権限だけにし、push を別の job に分ける #permission-boundary
- [A3] medium adopt: 図の検査が禁止の列挙で、iframe や javascript の href を通す / `index.html:80` で図をそのまま差し込んでいることを確認し、許可の列挙に変える #input-validation
- [A4] medium adopt: カリキュラム表の区切りが混在し、単純な分割では週 7 件にならない / 指摘の probe を実行し、Week 2〜4 が 6 件か 8 件になることを確認した #parse-rule
- [A5] high adopt: XML の解析だけでは、コメントや処理命令の中の要素が HTML として生きる / 指摘の probe を実行し、解析結果に svg しか出ないことを確認した #input-validation
- [A6] high adopt: action に GITHUB_TOKEN を渡さないと、書き込みできるトークンを action が自分で取る / action の token.ts と action.yml の OVERRIDE_GITHUB_TOKEN を確認した #permission-boundary
- [A7] medium adopt: 生成役に Read と Web の道具を同時に渡すと、トークンを外へ送る経路になる / Web の道具を渡さない形に変える #permission-boundary
- [A8] medium adopt: 反映の job が日番号・日付・種類を自分で確かめていない / 検査の項目に次の日の決定との照合が無いことを確認した #input-validation
- [A9] low adopt: url() の大文字や CSS エスケープの扱いが決まっていない / 属性の値を完全一致の許可にする #input-validation
- [A10] low adopt: workflow_call の secret の受け渡しが書かれていない / 姉妹サイトのワークフローが明示して渡していることを確認した #workflow-trigger
- [R1] high adopt: 実データが Day 7 で終わる前提のテストがあり、Day 8 が main に入ると単体テストが落ちてデプロイが止まる / 先頭 7 日分を写して試す形に直し、1 日足した写しで全テストを回す `tests/test_after_new_day.py` を足した。反映の job も push の前に単体テストを回す #test-fixture
- [R2] medium adopt: 図の無い日が検査を通り、テストだけが落ちる / 図を必須キーにした #input-validation
- [R3] medium adopt: 図の id が画面の id と重なると採点が動かない / id を ah で始まる名前だけに絞り、`index.html` の id が全部拒否されることをテストで確かめた #input-validation
- [R4] medium adopt: action が既定で auto の許可モードを足すため、道具の許可一覧が厳密な境界にならない / 許可モード dontAsk を明示した。手元の試しでサブエージェントの道具が通ったので、禁止の一覧にも足した #permission-boundary
- [R5] low adopt: 根の svg の transform や極端な viewBox が検査を通る / 根の transform を禁じ、viewBox の形・大きさ・縦横比に範囲を付けた #input-validation
- [R6] medium adopt: text の中で tspan の後ろに続く文字が検査で落ち、prompt の説明と食い違う / 親が text か tspan の時だけ許した #input-validation
- [R7] low adopt: カリキュラムの週の行が欠けても検査を通り、次の日の決定が例外で落ちる / 週が 1〜4 そろっていることを検査に足した #parse-rule
- [R8] low adopt: 片割れのサロゲートや深い入れ子の JSON で受け入れの検査が例外のまま落ちる / 受け入れのエラーに変え、空のファイルを残さないようにした #input-validation
- [R9] low adopt: 文字の欄の & が文字参照として読まれ、別の文字に化ける / 文字参照として読まれる書き方を検査で落とす（画面の `index.html` は変えていない） #input-validation
- [R10] low adopt: ワークフローのテストが、権限を緩める引数や起動条件の追加を見逃す / 起動条件・権限・claude_args を期待値との一致で比べる形にし、見逃していた 4 つの書き足しが落ちることを写しで確かめた #test-fixture
- [R11] low defer: /index.html の応答が 200 から 307 に変わる / 不具合ではないので PR の説明に書く #doc-contract
- [R12] low adopt: push の後にデプロイだけ失敗した時の復旧手順が文書に無い / `CLAUDE.md` に手順を足した #doc-contract
- [R13] low adopt: トークンの形の検査を文字参照で抜けられる / 文字参照を解いた文字列も調べ、成果物として残す前にも検査を回す #input-validation
