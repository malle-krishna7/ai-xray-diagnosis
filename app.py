from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from predict import predict_disease
import os

app = Flask(__name__, static_folder='static')

UPLOAD_FOLDER = 'static/uploads'
# Security: Limit the size of uploaded files to 5MB to prevent DoS attacks.
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
# Security: Allowed file extensions for uploads.
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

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
    # Security: Sanitize the filename to prevent path traversal attacks and validate file type.
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        condition, summary, suggestion, disease = predict_disease(file_path)
        return render_template("result.html", condition=condition, summary=summary, suggestion=suggestion, disease=disease, image_path=file_path)
    else:
        return "Invalid file type. Please upload an image (png, jpg, jpeg)."

if __name__ == '__main__':
    app.run(debug=True)
