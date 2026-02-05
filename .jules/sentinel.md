## 2026-02-05 - Path Traversal and Unrestricted File Upload in Flask
**Vulnerability:** Path traversal via `request.files` filename and lack of extension validation.
**Learning:** Flask's `request.files['key'].filename` is user-controlled and can contain `../` sequences. Without sanitization and extension checking, an attacker can overwrite arbitrary files (like the application code itself) or upload malicious scripts.
**Prevention:** Always use `werkzeug.utils.secure_filename` to sanitize filenames and implement a strict allowlist for file extensions.
