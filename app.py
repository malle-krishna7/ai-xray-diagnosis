from flask import Flask, render_template, request, abort
from werkzeug.utils import secure_filename
from predict import predict_disease
import os

app = Flask(__name__, static_folder='static')

# SECURITY: Define allowed extensions to prevent uploading malicious files
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if the file extension is allowed."""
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

    # SECURITY: Validate file extension and sanitize filename to prevent path traversal
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        condition, summary, suggestion, disease = predict_disease(file_path)
        return render_template("result.html", condition=condition, summary=summary, suggestion=suggestion, disease=disease, image_path=file_path)
    else:
        # SECURITY: Fail securely by not processing unallowed file types
        return "Invalid file type", 400

if __name__ == '__main__':
    # SECURITY: Disable debug mode in production to prevent info leakage
    app.run(debug=False)
