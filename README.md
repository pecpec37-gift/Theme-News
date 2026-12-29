# 5分で読むテーマNews

読みたいテーマを選んで「今すぐcheck」を押すと、Claude が最新ニュースを調べて、5分で読める日本語の「版」を作るスマホ向けアプリです。定時配信はしません。

- 公開URL: https://pecpec37-gift.github.io/Theme-News/
- テーマ: 半導体・光電融合 / 創薬・バイオテクノロジー / エネルギー・核融合 / 防衛 / 量子コンピュータ / 仮想通貨（暗号資産）
- 海外から見た日本: 米国発信 / 中国発信 / 台湾発信 / 韓国発信 / 欧州発信 / 東南アジア発信 の日本に関するニュース（その国・地域の媒体や政府発表だけを出典にします）

**どの企業・団体の公式サイトでもありません。** 公開されている報道や発表だけをもとに作成しています。投資・医療などの助言ではありません。

## 仕組み

1. アプリの「今すぐcheck」→ GitHub の Actions 画面が開く
2. **Run workflow** → 読みたいテーマにチェックを入れて実行（複数可。「★テーマ別 6つすべて」「★外国から見た日本 6つすべて」も選べます。最大3テーマずつ同時に処理。GitHubにログインしているリポジトリの持ち主だけが実行できます）
3. `.github/workflows/check.yml` が Claude（Anthropic API）を動かし、`news` ブランチの `data/<テーマ>/editions/<id>.json` に版を書く
4. `scripts/publish.py` が内容を検査して `data/<テーマ>/index.json` を更新し、`news` ブランチに push
5. 開いたままのアプリが1分ごとに確認し、新しい版を表示（5〜10分ほど）

## 初回の設定

1. **Settings → Secrets and variables → Actions → New repository secret**
   名前 `ANTHROPIC_API_KEY`、値は Anthropic Console（https://console.anthropic.com/）で作ったAPIキー
2. **Settings → Actions → General → Workflow permissions** を「Read and write permissions」にして Save
3. **Settings → Pages** で Source を「Deploy from a branch」、Branch を `main` / `(root)` にして Save

## ファイル

- `themes.json` … テーマとジャンル（アプリ・検査・指示文の共通の定義）
- `prompts/common.md` … 全テーマ共通の指示文とJSONの形
- `prompts/<テーマ>.md` … テーマごとの調べ方と注意
- `prompts/overseas.md` … 「海外から見た日本」6テーマ共通の方針（themes.json の `"base": "overseas"` で各地域の指示文の前に入る）
- `scripts/build_prompt.py` / `scripts/publish.py` … 指示文の組み立てと、版の検査・一覧更新
- テーマを増やすときは `themes.json` に追加し、`prompts/<key>.md` を作り、`check.yml` の `inputs` にチェックボックス（boolean）を足す

## 費用

実行のたびに Anthropic API の利用料（モデルの利用量と Web 検索の回数に応じた従量課金）がかかります。Claude のサブスクリプションとは別に請求されます。使いすぎが心配な場合は Anthropic Console で月の上限額を設定してください。

## 毎朝の自動配信

毎朝 6:05（日本時間）に、12テーマすべての版を自動で作ります（`check.yml` の `schedule`）。GitHub の定時実行は混み具合で数分〜数十分遅れることがあります。最大3テーマずつ同時に作るので、全部そろうのはおおむね7時前後です。「今すぐcheck」から選んで実行するしくみは、これまでどおり使えます。
