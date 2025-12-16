## 2024-05-20 - Path Traversal in File Uploads

**Vulnerability:** The application was vulnerable to path traversal because it used raw, user-provided filenames to construct the file path for uploads. An attacker could provide a malicious filename like `../../root/.ssh/authorized_keys` to write files to arbitrary locations on the server.

**Learning:** This vulnerability existed because of a failure to sanitize user input. Any user-controlled data that interacts with the file system, database, or shell must be treated as untrusted. In this case, the filename was the vector.

**Prevention:** Always use a well-vetted and framework-specific utility to sanitize user-provided filenames, such as `werkzeug.utils.secure_filename` in Flask applications. Never concatenate user input directly into file paths.
