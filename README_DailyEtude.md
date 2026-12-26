# Daily Etude

140字から書ける、作文・小説の練習サイトです。Etude（エチュード）は「練習曲」という意味で、毎日少しずつ書く練習をするために作りました。

- 公開先：https://telcation.f5.si/f/2026-09/260904/Daily-Etude/
- お知らせ・不具合の連絡：[@DailyEtude](https://x.com/DailyEtude)（X）
- 仕様書：[docs/spec_DailyEtude.md](docs/spec_DailyEtude.md)

## できること

- お題を引いて書く：11ジャンル・840語から単語を1つか2つ引き（2つの組み合わせは約32万通り）、140・500・800・1000字以内で書きます
- デイリーお題：1日1つ、全員に同じお題（単語1つと文字数）が出ます
- 判定：文字数・お題の語・縛り（カタカナ禁止など5種類）を、サーバーのPythonで判定します
- 下書き：入力が止まって3秒後に自動で保存し、どの端末からでも続きを書けます（5つまで）
- シェア：作品を画像（PNG）にして保存したり、URLで渡したりできます。Xには、文とハッシュタグ（#DailyEtude）とURLが入った投稿画面を開けます
- タイマー：書く画面で5〜60分を選び、時間になると画面と音で知らせます
- 整理：作品を1件ずつ削除でき、選んだ作品をテキストファイルに書き出せます
- 記録：書いた日のカレンダー、連続日数、かかった時間の平均を見られます
- 使い方：ログインしていなくても、全ページの最下部のリンクから読めます

## 使った技術

| 用途 | 使ったもの |
|---|---|
| 言語 | Python（3.11以降で動く書き方。PCは3.15） |
| Webの枠組み | Flask |
| ログイン | Flask-Login |
| なりすまし送信（CSRF）の対策 | Flask-WTF |
| データベース | SQLite と Flask-SQLAlchemy |
| 本文の暗号化 | cryptography（Fernet） |
| シェア画像 | Pillow |
| テスト | pytest |

## フォルダの構成

```
daily-etude/
├─ app.py               起動用のファイル
├─ dailyetude/          アプリ本体
│  ├─ __init__.py       アプリを作る create_app()
│  ├─ views.py          画面と処理（お題・下書き・作品・シェア・記録）
│  ├─ auth.py           登録・ログイン・パスワードの変更・退会
│  ├─ admin.py          管理人だけのページ（利用状況・控え）
│  ├─ models.py         テーブルの定義
│  ├─ domain/           Flask を使わない部品（判定・お題・集計・画像など）
│  ├─ templates/        画面（HTML）
│  └─ static/           見た目（CSS）と画面の動き（JavaScript）
├─ data/
│  ├─ words.json        お題の単語
│  ├─ readings.json     お題の語の読み
│  └─ fonts/            シェア画像の書体とライセンス
├─ tests/               テスト
├─ docs/                仕様書
└─ requirements.txt     使うパッケージの一覧
```

## PCで動かす手順

コマンドはどれも、リポジトリのフォルダ（daily-etude）で実行します。

1. 仮想環境を作って有効にしてから、パッケージを入れます

```
python -m pip install -r requirements.txt
```

2. テストを実行し、すべて通ることを確かめます

```
python -m pytest
```

3. アプリを起動し、表示された http://127.0.0.1:5000 をブラウザで開きます

```
python app.py
```

- データベースは、初めて起動したときに instance/dailyetude.sqlite3 に作られます
- ログインの鍵は、初めて起動したときに instance/secret_key.txt に自動で作られます
- ログインの情報はHTTPSでだけ送る設定です。PCで確かめるときは、http://127.0.0.1 でも動く Chrome か Edge を使います
- instance フォルダは、リポジトリに入れません

### 訓練校のPCで動かすとき

訓練校のPCは、pip.exe と、SQLAlchemy のコンパイル済みのファイルがブロックされます。

- pip と pytest は、`python -m pip`・`python -m pytest` の形で実行します
- SQLAlchemy は、環境変数 `DISABLE_SQLALCHEMY_CEXT=1` を設定してから、`--no-binary sqlalchemy` を付けて入れ直します（コンパイル済みのファイルを作らない版になります）

## 本番への反映手順

1. テストがすべて通ることを確かめ、コミットして GitHub にプッシュします
2. 次のコマンドで、アップロード用のzipを作ります。1つ上のフォルダに DailyEtude_upload.zip ができます

```
git archive --format=zip -o ../DailyEtude_upload.zip HEAD ":(exclude).idea"
```

3. zipを専用のページからアップロードします。サーバーの管理者が許可すると反映されます

### 気をつけること

- zipの直下に app.py と requirements.txt を置きます。フォルダで包んだり、.idea を入れたりすると受け付けられません
- zipに instance フォルダを入れません。入れると、本番のデータベースと鍵が上書きされます（上のコマンドで作れば入りません）
- 新しいテーブルは、起動したときに自動で作られます。今あるテーブルの列を変えるときは、データベースを作り直さず、データを残したまま列を足します（作り直すと、全員の作品とアカウントが消えます）

### 鍵

| 鍵 | 用途 | 置き場所 |
|---|---|---|
| ログインの鍵 | ログインの状態などを守る | 環境変数 DAILYETUDE_SECRET_KEY。なければ instance/secret_key.txt に自動で作る |
| 本文の鍵 | 本文を暗号化する | 環境変数 DAILYETUDE_ENCRYPTION_KEY |

- 鍵の値は、リポジトリやチャットに出しません
- 本文の鍵をなくすと、本文は読めなくなります

### データベースの控え

- 管理人のアカウントでログインし、アカウント→利用状況→「控えをダウンロード」で取ります
- 控えは人に渡さず、30日以内に消します（「作品の保存と公開について」のページでの約束です）
- 戻すときは、控えの名前を dailyetude.sqlite3 に変え、本番の instance フォルダのものと置き換えます
- 本文を読める状態に戻すには、控えを取ったときの本文の鍵も必要です

### 管理人の決め方

管理人のユーザー名から作った印（SHA-256）を、dailyetude/domain/admin.py の ADMIN_MARK に入れています。ユーザー名を変えるときは、印も作り直します。

## ライセンス

### 書体

シェア画像に使う書体は、SIL Open Font License 1.1 で配られているものです。ライセンスの文書は書体と同じフォルダにあります。

| 書体 | ファイル | ライセンスの文書 |
|---|---|---|
| Noto Serif JP（明朝） | data/fonts/NotoSerifJP_Regular.otf | data/fonts/OFL_NotoSerifJP.txt |
| Noto Sans JP（ゴシック） | data/fonts/NotoSansJP_Regular.ttf | data/fonts/OFL_NotoSansJP.txt |

### 使ったパッケージ

Flask、Flask-Login、Flask-WTF、Flask-SQLAlchemy、cryptography、Pillow、pytest は、それぞれのライセンス（BSD・MIT・Apache など）で配られているものを、requirements.txt で入れて使っています。リポジトリにはパッケージ本体を入れていません。
