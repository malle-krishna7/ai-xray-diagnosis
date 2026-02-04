from flask import Flask, render_template, request
from predict import predict_disease
import os
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder='static')

# SECURITY: Set upload folder and allowed extensions to prevent path traversal and malicious uploads
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    # SECURITY: Validate that the file is present in the request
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

        # Call the prediction logic
        condition, summary, suggestion, disease = predict_disease(file_path)
        return render_template("result.html",
                               condition=condition,
                               summary=summary,
                               suggestion=suggestion,
                               disease=disease,
                               image_path=file_path)
    else:
        # SECURITY: Provide a generic error message for invalid file types
        return "Invalid file type. Only PNG, JPG, and JPEG are allowed.", 400

if __name__ == '__main__':
    # SECURITY: Debug mode MUST be False in production to prevent info leakage and RCE
    app.run(debug=False)
