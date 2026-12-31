---
name: deliverable-folder-open
description: Apply on Windows after finalizing user-facing deliverables (docs, tables, images, export bundles) to reveal the primary deliverable in File Explorer.
---

# Auto-Reveal Final Deliverables in File Explorer

- On Windows, once a primary user-facing deliverable is finalized (spec, architecture/deploy guide, spreadsheet, final image, export bundle), open File Explorer highlighting the main file (only 1 window per delivery):
  ```powershell
  Start-Process explorer.exe -ArgumentList '/select,"<absolute-path-to-main-file>"'
  ```
- **Skip revealing** for routine incremental code edits, scratch/temp files, or pure Q&A.
- Skip whenever the user asks not to pop up Explorer.
