#!/usr/bin/env python3
import os
import logging
import tempfile
import shutil
import subprocess
from pathlib import Path
from typing import Dict

from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ContextTypes, filters

from docx import Document

# -------- CONFIG --------
TOKEN = os.getenv("TG_BOT_TOKEN")   # lấy token từ biến môi trường
TEMPLATE_PATH = "template.docx"     # file mẫu sẽ nằm cùng thư mục khi deploy
# ------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def parse_message(text: str) -> Dict[str, str]:
    result = {}
    for line in text.splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            result[key.strip().upper()] = val.strip()
    return result

def replace_placeholders(src_docx: str, dst_docx: str, values: Dict[str, str]):
    doc = Document(src_docx)

    def replace_para(para):
        text = para.text
        mapping = {
            "{{TEN}}": values.get("TEN", ""),
            "{{DIACHI}}": values.get("DIACHI", ""),
            "{{SDT}}": values.get("SDT", ""),
            "{{model}}": values.get("MODEL", ""),
            "{{tinhtrang}}": values.get("TINHTRANG", ""),
        }
        for k, v in mapping.items():
            if k in text:
                text = text.replace(k, v)
        para.clear()
        para.add_run(text)

    for para in doc.paragraphs:
        replace_para(para)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    replace_para(para)

    doc.save(dst_docx)

def convert_to_pdf(docx_path: str, pdf_path: str):
    soffice = shutil.which("soffice")
    if soffice is None:
        raise RuntimeError("LibreOffice (soffice) not found!")

    outdir = os.path.dirname(pdf_path) or "."
    subprocess.run([
        soffice, "--headless", "--convert-to", "pdf", "--outdir", outdir, docx_path
    ], check=True)

    generated_pdf = str(Path(outdir) / (Path(docx_path).stem + ".pdf"))
    shutil.move(generated_pdf, pdf_path)


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Gửi tin nhắn theo định dạng:\n\n"
        "TEN: ...\nDIACHI: ...\nSDT: ...\nmodel: ...\ntinhtrang: ...\n\n"
        "Tôi sẽ trả về PDF đã điền."
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    values = parse_message(text)

    with tempfile.TemporaryDirectory() as tmp:
        filled_docx = os.path.join(tmp, "filled.docx")
        out_pdf = os.path.join(tmp, "filled.pdf")

        # Replace
        try:
            replace_placeholders(TEMPLATE_PATH, filled_docx, values)
        except Exception as e:
            return await update.message.reply_text(f"Lỗi xử lý template: {e}")

        # Convert PDF với LibreOffice
        try:
            convert_to_pdf(filled_docx, out_pdf)
        except Exception as e:
            return await update.message.reply_text(f"Lỗi convert PDF: {e}")

        await update.message.reply_document(
            document=open(out_pdf, "rb"),
            filename="form_filled.pdf"
        )


def main():
    token = TOKEN
    if not token:
        raise RuntimeError("Thiếu TG_BOT_TOKEN!")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_text))

    app.run_polling()


if __name__ == "__main__":
    main()
