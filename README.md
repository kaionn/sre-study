# SRE Daily Study

SRE / インフラのプロフェッショナルを目指す、毎日10分の学習サイト。

- 毎朝、その日のテーマのミニ解説とクイズ5問が追加される
- 週1回は障害対応のシナリオ問題
- 回答履歴と弱点はブラウザに保存され、間違えた問題が復習に出る

## 使い方

`index.html` をブラウザで開くだけ（Cloudflare Workers で公開）。

- **今日のクイズ**: その日の5問に挑戦
- **テーマ別**: 過去分をテーマごとに解き直し
- **弱点復習**: 間違えた問題だけ再出題

## 構成

- `index.html` — クイズアプリ本体
- `data/days/day-NNN.json` — 問題データの正本（1 日 1 ファイル）
- `quizzes.js` — 画面が読む問題データ。正本から `scripts/build_quizzes.py` が作る（手で編集しない）
- `CURRICULUM.md` — 全体カリキュラム
- `prompts/daily-quiz.md` — 毎日の生成役への指示
- `scripts/` — 次の日の決定、受け入れ、検査、組み立て
- `.github/workflows/` — 毎日の生成・検査・デプロイ

## 毎日の更新

GitHub Actions の `daily-quiz.yml` が毎朝 06:47（JST）に動き、次の 1 日分を作って検査し、通ったものだけを公開する。
流れと、変える時に守ることは `CLAUDE.md` に書いてある。

手元で確かめるコマンド:

```sh
python3 -m unittest discover -s tests -t .
python3 scripts/validate_quizzes.py
python3 scripts/build_quizzes.py --check
```

## 学習ルール

1. まず答えを見ずに解く（思い出す練習が定着の本体）
2. 解説を読んで、間違えた理由を1行で言語化する
3. 週次シナリオは「最初に何を見るか」の判断を鍛える
