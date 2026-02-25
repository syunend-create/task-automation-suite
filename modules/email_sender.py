"""
Email Sender
SMTP を使ったメール自動送信
"""

import logging
import os
import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from string import Template
from typing import Any, Dict, List, Optional, Union

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class EmailSender:
    """SMTP メール送信クラス"""

    def __init__(
        self,
        smtp_host: Optional[str] = None,
        smtp_port: Optional[int] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        use_tls: bool = True,
    ):
        self.smtp_host = smtp_host or os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.username = username or os.getenv("SMTP_USERNAME")
        self.password = password or os.getenv("SMTP_PASSWORD")
        self.use_tls = use_tls

        if not self.username or not self.password:
            raise ValueError(".env に SMTP_USERNAME / SMTP_PASSWORD を設定してください")

    def send(
        self,
        to: Union[str, List[str]],
        subject: str,
        body: str,
        is_html: bool = False,
        attachments: Optional[List[Path]] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        from_name: Optional[str] = None,
    ) -> bool:
        """
        メールを送信します

        Returns:
            送信成功なら True
        """
        msg = MIMEMultipart("alternative" if is_html else "mixed")
        msg["From"] = f"{from_name} <{self.username}>" if from_name else self.username
        to_list = [to] if isinstance(to, str) else to
        msg["To"] = ", ".join(to_list)
        msg["Subject"] = subject
        if cc:
            msg["Cc"] = ", ".join(cc)

        msg.attach(MIMEText(body, "html" if is_html else "plain", "utf-8"))

        if attachments:
            for fp in attachments:
                fp = Path(fp)
                with open(fp, "rb") as fh:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(fh.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename={fp.name}")
                msg.attach(part)

        all_to = to_list + (cc or []) + (bcc or [])
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as srv:
                if self.use_tls:
                    srv.starttls()
                srv.login(self.username, self.password)
                srv.sendmail(self.username, all_to, msg.as_string())
            logger.info(f"送信成功: {subject} → {', '.join(to_list)}")
            return True
        except smtplib.SMTPException as e:
            logger.error(f"送信失敗: {e}")
            return False

    def send_bulk(
        self,
        recipients: List[Dict[str, Any]],
        subject_template: str,
        body_template: str,
        is_html: bool = False,
    ) -> Dict[str, int]:
        """
        テンプレートを使った一括送信

        Args:
            recipients: [{"email": "...", "name": "...", ...}, ...]
            subject_template: 件名テンプレート (string.Template 形式)
            body_template: 本文テンプレート

        Returns:
            {"success": n, "failed": n}
        """
        success = failed = 0
        for r in recipients:
            try:
                subject = Template(subject_template).safe_substitute(r)
                body = Template(body_template).safe_substitute(r)
                if self.send(to=r["email"], subject=subject, body=body, is_html=is_html):
                    success += 1
                else:
                    failed += 1
            except Exception as e:
                logger.error(f"送信エラー [{r.get('email', '?')}]: {e}")
                failed += 1

        logger.info(f"一括送信完了: 成功 {success} / 失敗 {failed}")
        return {"success": success, "failed": failed}

    @staticmethod
    def html_template(title: str, body: str, footer: str = "") -> str:
        """シンプルな HTML メールテンプレートを生成します"""
        return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{title}</title>
<style>
  body{{font-family:'Helvetica Neue',Arial,sans-serif;margin:0;padding:20px;background:#f5f5f5}}
  .box{{max-width:600px;margin:0 auto;background:#fff;padding:40px;border-radius:8px;box-shadow:0 2px 4px rgba(0,0,0,.1)}}
  h1{{color:#333;border-bottom:2px solid #4CAF50;padding-bottom:10px}}
  p{{color:#666;line-height:1.6}}
  .footer{{margin-top:30px;padding-top:20px;border-top:1px solid #eee;color:#999;font-size:12px}}
</style>
</head>
<body>
<div class="box">
<h1>{title}</h1>
{body}
<div class="footer">{footer}</div>
</div>
</body>
</html>"""
