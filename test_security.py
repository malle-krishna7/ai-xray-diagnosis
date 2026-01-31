import os
import unittest
import io
import sys
from unittest.mock import MagicMock

# Mock torch and torchvision before importing app
mock_torch = MagicMock()
sys.modules['torch'] = mock_torch
sys.modules['torch.nn'] = MagicMock()
sys.modules['torchvision'] = MagicMock()
sys.modules['torchvision.models'] = MagicMock()
sys.modules['torchvision.transforms'] = MagicMock()

# Also mock predict_disease
import predict
predict.predict_disease = MagicMock(return_value=("Healthy", "No signs of disease", "Keep up the good work", "None"))

from app import app

class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.app = app.test_client()
        if not os.path.exists('static/uploads'):
            os.makedirs('static/uploads')

    def tearDown(self):
        # Clean up any files created during tests
        paths_to_check = [
            'static/malicious.txt',
            'malicious.txt',
            'static/uploads/malicious.txt',
            'static/uploads/test.html',
            'static/uploads/test.jpg'
        ]
        for p in paths_to_check:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except:
                    pass

    def test_path_traversal_prevention(self):
        # We try to upload a file with a filename that points to the parent directory
        filename = '../malicious.txt'
        # Note: we need an allowed extension for it to even reach the save part now
        filename = '../malicious.jpg'
        data = {
            'xray': (io.BytesIO(b"dummy image data"), filename)
        }
        response = self.app.post('/predict', data=data, content_type='multipart/form-data')

        # Check that it did NOT save to the parent directory
        vulnerable_path = 'static/malicious.jpg'
        if os.path.exists(vulnerable_path):
            self.fail(f"Vulnerability still present: File saved to {vulnerable_path}")

        if os.path.exists('malicious.jpg'):
            self.fail("Vulnerability still present: File saved to root directory")

        # Check that it WAS saved safely in the uploads directory (with sanitized name)
        safe_path = 'static/uploads/malicious.jpg'
        self.assertTrue(os.path.exists(safe_path), "File should be saved safely in UPLOAD_FOLDER")

    def test_invalid_extension_prevention(self):
        # Test if we can upload a non-image file
        filename = 'test.html'
        data = {
            'xray': (io.BytesIO(b"<html><body>hacked</body></html>"), filename)
        }
        response = self.app.post('/predict', data=data, content_type='multipart/form-data')

        # Should return 400 Bad Request
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"File type not allowed", response.data)

        # File should NOT exist
        self.assertFalse(os.path.exists('static/uploads/test.html'))

    def test_valid_extension(self):
        # Test a valid file upload
        filename = 'test.jpg'
        data = {
            'xray': (io.BytesIO(b"dummy image data"), filename)
        }
        response = self.app.post('/predict', data=data, content_type='multipart/form-data')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(os.path.exists('static/uploads/test.jpg'))

if __name__ == '__main__':
    unittest.main()
