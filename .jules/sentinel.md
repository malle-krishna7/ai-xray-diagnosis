## 2024-07-23 - Path Traversal in File Uploads
**Vulnerability:** The application used user-provided filenames directly to save uploaded files without sanitization. An attacker could use a filename like `../../app.py` to overwrite critical files.
**Learning:** The application implicitly trusted user-controlled data (the filename) in a security-sensitive context (filesystem writes). This is a classic example of why all user input must be treated as untrusted.
**Prevention:** Before using any user-provided data for filesystem operations, it must be sanitized. In a Flask application, the `werkzeug.utils.secure_filename` function is the standard way to mitigate this risk.
