from flask import Flask, render_template, request
from predict import predict_disease
import os
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder='static')

# Configuration for file uploads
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
        return "No file uploaded", 400

    file = request.files['xray']

    if file.filename == '':
        return "No selected file", 400

    # Security: Validate file extension and sanitize filename to prevent path traversal
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)

        # Security: ensure secure_filename didn't return an empty string
        if not filename:
            return "Invalid filename", 400

        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        condition, summary, suggestion, disease = predict_disease(file_path)
        return render_template("result.html",
                               condition=condition,
                               summary=summary,
                               suggestion=suggestion,
                               disease=disease,
                               image_path=file_path)
    else:
        return "File type not allowed. Please upload a PNG, JPG, or JPEG image.", 400

if __name__ == '__main__':
    # Security: Disable debug mode to prevent exposure of the Werkzeug debugger
    app.run(debug=False)
