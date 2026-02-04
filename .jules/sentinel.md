## 2025-05-14 - Path Traversal and Unrestricted File Upload in Flask
**Vulnerability:** The application was using user-provided filenames directly in `os.path.join` with an upload directory, allowing for path traversal attacks. It also lacked file extension validation, allowing arbitrary file uploads.
**Learning:** Even simple file upload features can be critical vulnerabilities if filenames are not sanitized and extensions are not validated. Flask's debug mode being enabled in production-ready code is another common risk.
**Prevention:** Always use `werkzeug.utils.secure_filename` to sanitize filenames and implement a strict allow-list for file extensions. Ensure `debug=False` is set in the main application entry point.
