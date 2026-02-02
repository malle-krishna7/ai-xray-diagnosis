## 2025-02-11 - [Path Traversal and Arbitrary File Upload in Flask]
**Vulnerability:** Unsanitized file uploads allowed arbitrary file paths and types to be written to the server.
**Learning:** Using `request.files['key'].filename` directly is dangerous as it can contain `../` or malicious extensions.
**Prevention:** Always use `werkzeug.utils.secure_filename` and validate extensions against a strict allow-list before saving.
