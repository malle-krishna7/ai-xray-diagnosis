from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from predict import predict_disease
import os

app = Flask(__name__, static_folder='static')

UPLOAD_FOLDER = 'static/uploads'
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

    # Sanitize the filename to prevent path traversal attacks.
    # For example, a filename like "../../../etc/passwd" could be used to
    # overwrite sensitive files. secure_filename ensures the filename is safe.
    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)
    condition, summary, suggestion, disease = predict_disease(file_path)
    return render_template("result.html", condition=condition, summary=summary, suggestion=suggestion, disease=disease, image_path=file_path)

if __name__ == '__main__':
    app.run(debug=True)
