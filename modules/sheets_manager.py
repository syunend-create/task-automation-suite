"""
Google Sheets Manager
Google Sheets API を使ったスプレッドシート操作
"""

import logging
import os
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

load_dotenv()
logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.readonly",
]


class SheetsManager:
    """Google Sheets API ラッパー"""

    def __init__(self, credentials_path: Optional[str] = None):
        cred_path = credentials_path or os.getenv(
            "GOOGLE_CREDENTIALS_PATH", "credentials.json"
        )
        creds = Credentials.from_service_account_file(cred_path, scopes=SCOPES)
        self._sheets = build("sheets", "v4", credentials=creds).spreadsheets()
        logger.info("Google Sheets API 初期化完了")

    # ──────────────────────────────────────────────
    # 読み取り
    # ──────────────────────────────────────────────
    def read(self, spreadsheet_id: str, range_name: str) -> List[List[Any]]:
        """指定範囲のデータを 2 次元リストで返します"""
        result = (
            self._sheets.values()
            .get(spreadsheetId=spreadsheet_id, range=range_name)
            .execute()
        )
        values = result.get("values", [])
        logger.info(f"read: {len(values)} 行")
        return values

    def read_as_dicts(
        self, spreadsheet_id: str, range_name: str, header_row: int = 0
    ) -> List[Dict[str, Any]]:
        """ヘッダー付き辞書リストとして返します"""
        values = self.read(spreadsheet_id, range_name)
        if not values:
            return []

        headers = values[header_row]
        rows = []
        for row in values[header_row + 1 :]:
            rows.append(
                {headers[i]: (row[i] if i < len(row) else "") for i in range(len(headers))}
            )
        return rows

    # ──────────────────────────────────────────────
    # 書き込み / 追記
    # ──────────────────────────────────────────────
    def write(
        self,
        spreadsheet_id: str,
        range_name: str,
        values: List[List[Any]],
        value_input_option: str = "USER_ENTERED",
    ) -> Dict:
        """指定範囲にデータを書き込みます"""
        body = {"values": values}
        result = (
            self._sheets.values()
            .update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption=value_input_option,
                body=body,
            )
            .execute()
        )
        logger.info(f"write: {result.get('updatedCells', 0)} セル更新")
        return result

    def append(
        self,
        spreadsheet_id: str,
        range_name: str,
        values: List[List[Any]],
        value_input_option: str = "USER_ENTERED",
    ) -> Dict:
        """データを追記します"""
        body = {"values": values}
        result = (
            self._sheets.values()
            .append(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption=value_input_option,
                insertDataOption="INSERT_ROWS",
                body=body,
            )
            .execute()
        )
        logger.info(f"append: {result.get('updates', {}).get('updatedRows', 0)} 行追加")
        return result

    # ──────────────────────────────────────────────
    # ユーティリティ
    # ──────────────────────────────────────────────
    def find_row(
        self,
        spreadsheet_id: str,
        range_name: str,
        column_index: int,
        search_value: str,
    ) -> Optional[Tuple[int, List[Any]]]:
        """特定の値を持つ行を検索します。(行インデックス, 行データ) を返します"""
        values = self.read(spreadsheet_id, range_name)
        for i, row in enumerate(values):
            if column_index < len(row) and row[column_index] == search_value:
                return (i, row)
        return None

    def clear(self, spreadsheet_id: str, range_name: str) -> Dict:
        """指定範囲のデータをクリアします"""
        result = (
            self._sheets.values()
            .clear(spreadsheetId=spreadsheet_id, range=range_name)
            .execute()
        )
        logger.info(f"clear: {range_name}")
        return result
