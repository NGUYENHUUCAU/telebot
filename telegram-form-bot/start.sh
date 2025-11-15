#!/bin/bash
# Start LibreOffice headless rồi chạy bot
/usr/bin/soffice --headless --invisible --nologo --nofirststartwizard &
python3 bot_fill_form.py
