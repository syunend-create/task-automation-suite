# Task Automation Suite ⚙️

Google Sheets 連携とメール自動送信を組み合わせた業務自動化ツールです。

## 機能

- **sheets-export** — スプレッドシートのデータを CSV 出力
- **sheets-append** — CSV からスプレッドシートに行を追記
- **email-blast** — スプレッドシートの宛先リストにテンプレートメールを一括送信
- **ドライラン** — 実際には送信せずに動作確認

## セットアップ

### 1. 必要条件
- Python 3.10+
- Google Cloud プロジェクト (サービスアカウント認証)
- Gmail などの SMTP アカウント

### 2. インストール
```bash
git clone https://github.com/syunend-create/task-automation-suite
cd task-automation-suite
pip install -r requirements.txt
```

### 3. Google 認証の設定
1. [Google Cloud Console](https://console.cloud.google.com/) でサービスアカウントを作成
2. JSON キーをダウンロードして `credentials.json` として保存
3. Google Sheets API を有効化
4. スプレッドシートをサービスアカウントのメールと共有

### 4. 環境変数の設定
```bash
cp .env.example .env
# .env を編集して認証情報を設定
```

## 使い方

### スプレッドシートを CSV に出力
```bash
python main.py sheets-export \
  --sheet-id "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms" \
  --range "Sheet1!A:Z" \
  -o output.csv
```

### CSV からスプレッドシートに追記
```bash
python main.py sheets-append \
  --sheet-id "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms" \
  --range "Sheet1" \
  --data-file new_data.csv
```

### スプレッドシートからメール一括送信
スプレッドシートの列: `name`, `email`, `message` が必要です。

```bash
# ドライラン (確認のみ)
python main.py email-blast \
  --sheet-id "SHEET_ID" \
  --dry-run

# 実際に送信
python main.py email-blast \
  --sheet-id "SHEET_ID" \
  --subject "$name 様へのお知らせ" \
  --template mail_template.txt
```

### メール本文テンプレート
`mail_template.txt` の例:
```
$name 様

いつもお世話になっております。

$message

ご不明な点がございましたらお気軽にご連絡ください。

よろしくお願いいたします。
```

## ファイル構成

```
task-automation-suite/
├── main.py                    # CLI エントリーポイント
├── modules/
│   ├── sheets_manager.py      # Google Sheets 操作
│   └── email_sender.py        # メール送信
├── requirements.txt
└── .env.example
```

## 技術スタック
- **Google Sheets API v4** — スプレッドシート操作
- **smtplib** — SMTP メール送信
- **Python 3.10+**

## ライセンス
MIT License
