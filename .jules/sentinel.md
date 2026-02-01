## 2025-02-01 - Path Traversal and Unrestricted File Upload Fix
**Vulnerability:** The application was using user-provided filenames directly in `os.path.join`, allowing path traversal. It also lacked file extension validation, allowing arbitrary file uploads.
**Learning:** Flask applications that handle file uploads must always sanitize filenames with `secure_filename` and implement an allowlist of expected file extensions. Relying on the user's browser or frontend validation is insufficient.
**Prevention:** Always use `werkzeug.utils.secure_filename` and a strict file extension allowlist for any file upload functionality.
