from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from predict import predict_disease
import os

app = Flask(__name__, static_folder='static')

app.config['UPLOAD_FOLDER'] = 'static/uploads'
# ✅ GOOD: Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ✅ GOOD: File extension allowlist to prevent malicious uploads (e.g., .py, .sh)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    """Checks if the file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'xray' not in request.files:
        return "No file uploaded", 400
    file = request.files['xray']
    if file.filename == '':
        return "No selected file", 400

    # ✅ GOOD: Validate file extension before processing
    if not allowed_file(file.filename):
        return "Invalid file type. Only png, jpg, jpeg are allowed.", 400

    # ✅ GOOD: Sanitize filename to prevent path traversal (e.g., ../../etc/passwd)
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    file.save(file_path)

    try:
        condition, summary, suggestion, disease = predict_disease(file_path)
        return render_template("result.html", condition=condition, summary=summary, suggestion=suggestion, disease=disease, image_path=file_path)
    except Exception as e:
        # ✅ GOOD: Secure error handling - don't leak details in production
        app.logger.error(f"Prediction error: {e}")
        return "An error occurred during processing.", 500

if __name__ == '__main__':
    # ✅ GOOD: Debug mode disabled for production to prevent info leakage/RCE
    app.run(debug=False)
