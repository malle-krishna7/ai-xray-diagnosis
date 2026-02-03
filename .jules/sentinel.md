## 2025-05-15 - [Path Traversal in Flask File Upload]
**Vulnerability:** User-provided filenames were used directly in `os.path.join`, allowing arbitrary file upload/overwrite via path traversal (e.g., `../../app.py`).
**Learning:** Even with simple applications, default file handling is often insecure. `secure_filename` from `werkzeug` is the standard fix in Flask.
**Prevention:** Always sanitize filenames using `secure_filename` and enforce a strict extension allowlist.
