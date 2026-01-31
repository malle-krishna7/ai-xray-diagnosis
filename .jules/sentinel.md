## 2026-01-31 - Path Traversal in Flask File Uploads
**Vulnerability:** User-provided filenames in `request.files` were used directly in `os.path.join` to determine the save location, allowing attackers to overwrite arbitrary files on the server using `../` sequences.
**Learning:** Flask/Werkzeug does not automatically sanitize filenames from uploaded files. Always use `werkzeug.utils.secure_filename` to ensure the filename is safe.
**Prevention:** Always sanitize any user-provided filename before using it in file path operations. Additionally, implement an allowed extensions check (allowlist) to prevent uploading malicious scripts or other unexpected file types.
