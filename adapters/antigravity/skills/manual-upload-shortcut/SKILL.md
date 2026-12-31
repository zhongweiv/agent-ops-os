---
name: manual-upload-shortcut
description: Apply when a file upload or final browser click requires manual user interaction due to security, CAPTCHA, or auth limits; prepare to 99%, stage files flat, and give a copyable path block.
---

# Minimal User Effort & Manual Upload Handoff

1. **Prepare to 99% before handing off**: Navigate to the target page, open the upload dialog, select all options, and fill every field or prompt so the user only makes 1-2 unavoidable clicks.
2. **Reliable path handoff**:
   - Do not assume terminal clipboard commands reach the host desktop clipboard.
   - Stage all files to upload in numbered order inside one flat folder (e.g., `READY-TO-UPLOAD`).
   - Open the file manager selecting the first file and include a tiny standalone `text` code block with the absolute path for one-click copy-paste.
