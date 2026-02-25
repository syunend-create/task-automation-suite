#!/usr/bin/env python3
"""
Task Automation Suite
Google Sheets 連携・メール自動送信ツール
"""

import argparse
import csv
import logging
from pathlib import Path
from string import Template

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────
# CLI パーサー
# ──────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Task Automation Suite",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
コマンド例:
  # スプレッドシートのデータを CSV 出力
  python main.py sheets-export --sheet-id SHEET_ID --range "Sheet1!A:Z" -o data.csv

  # スプレッドシートからメール一括送信
  python main.py email-blast --sheet-id SHEET_ID --range "Sheet1!A1:D100"

  # CSV からスプレッドシートに追記
  python main.py sheets-append --sheet-id SHEET_ID --range "Sheet1" --data-file data.csv
""",
    )
    sub = p.add_subparsers(dest="command")

    # sheets-export
    ep = sub.add_parser("sheets-export", help="スプレッドシートを CSV に出力")
    ep.add_argument("--sheet-id", required=True)
    ep.add_argument("--range", required=True)
    ep.add_argument("-o", "--output", default="output.csv")

    # sheets-append
    ap = sub.add_parser("sheets-append", help="CSV からスプレッドシートに追記")
    ap.add_argument("--sheet-id", required=True)
    ap.add_argument("--range", required=True)
    ap.add_argument("--data-file", required=True)

    # email-blast
    mp = sub.add_parser("email-blast", help="スプレッドシートからメール一括送信")
    mp.add_argument("--sheet-id", required=True)
    mp.add_argument("--range", default="Sheet1!A1:Z1000")
    mp.add_argument("--subject", default="$name 様へのお知らせ")
    mp.add_argument("--template", help="本文テンプレートファイル")
    mp.add_argument("--dry-run", action="store_true", help="実際には送信しない")

    return p


# ──────────────────────────────────────────────────────────
# コマンド実装
# ──────────────────────────────────────────────────────────

def cmd_sheets_export(args) -> None:
    from modules.sheets_manager import SheetsManager

    sheets = SheetsManager()
    values = sheets.read(args.sheet_id, args.range)

    out = Path(args.output)
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows(values)
    logger.info(f"出力完了: {out} ({len(values)} 行)")


def cmd_sheets_append(args) -> None:
    from modules.sheets_manager import SheetsManager

    with open(args.data_file, encoding="utf-8-sig") as fh:
        values = list(csv.reader(fh))

    SheetsManager().append(args.sheet_id, args.range, values)
    logger.info(f"追記完了: {len(values)} 行")


def cmd_email_blast(args) -> None:
    from modules.sheets_manager import SheetsManager
    from modules.email_sender import EmailSender

    sheets = SheetsManager()
    recipients = sheets.read_as_dicts(args.sheet_id, args.range)
    logger.info(f"{len(recipients)} 件の宛先を読み込みました")

    if args.dry_run:
        logger.info("[ドライラン] 実際には送信しません")
        for r in recipients[:5]:
            logger.info(f"  → {r.get('email', '?')} / {r.get('name', '?')}")
        return

    if args.template:
        body_tpl = Path(args.template).read_text(encoding="utf-8")
    else:
        body_tpl = (
            "$name 様\n\nいつもお世話になっております。\n\n$message\n\n"
            "よろしくお願いいたします。\n"
        )

    result = EmailSender().send_bulk(
        recipients=recipients,
        subject_template=args.subject,
        body_template=body_tpl,
    )
    logger.info(f"完了: 成功 {result['success']} / 失敗 {result['failed']}")


# ──────────────────────────────────────────────────────────
# エントリーポイント
# ──────────────────────────────────────────────────────────

COMMANDS = {
    "sheets-export": cmd_sheets_export,
    "sheets-append": cmd_sheets_append,
    "email-blast": cmd_email_blast,
}


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        COMMANDS[args.command](args)
    except Exception as e:
        logger.error(f"エラー: {e}")
        raise


if __name__ == "__main__":
    main()
