## 2024-05-20 - Path Traversal in File Upload
**Vulnerability:** Path traversal in the file upload functionality in `app.py`.
**Learning:** The application was using the user-provided filename directly without sanitization, allowing an attacker to use `../` sequences to write files to arbitrary locations on the server.
**Prevention:** Always use a library function like `werkzeug.utils.secure_filename` to sanitize user-provided filenames before using them in file paths.
