from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from predict import predict_disease
import os

app = Flask(__name__, static_folder='static')

# SECURITY: Set upload folder and allowed extensions to prevent path traversal and malicious uploads
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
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
        return "No file uploaded"

    file = request.files['xray']

    if file.filename == '':
        return "No selected file"

    # SECURITY: Validate file extension and sanitize filename to prevent path traversal
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        condition, summary, suggestion, disease = predict_disease(file_path)
        return render_template("result.html", condition=condition, summary=summary, suggestion=suggestion, disease=disease, image_path=file_path)
    else:
        # SECURITY: Generic error message for invalid file types to avoid leaking internal info
        return "Invalid file type. Only PNG, JPG, and JPEG are allowed."

if __name__ == '__main__':
    # SECURITY: Ensure debug mode is disabled in production
    app.run(debug=False)
