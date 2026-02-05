import sys
from unittest.mock import MagicMock, patch

# Mock heavy dependencies before they are imported
mock_torch = MagicMock()
mock_torchvision = MagicMock()
sys.modules['torch'] = mock_torch
sys.modules['torch.nn'] = MagicMock()
sys.modules['torchvision'] = mock_torchvision
sys.modules['torchvision.models'] = MagicMock()
sys.modules['torchvision.transforms'] = MagicMock()

import unittest
from app import app
import os
import io

class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        if not os.path.exists('static/uploads'):
            os.makedirs('static/uploads')

    def tearDown(self):
        # Clean up any files created during testing
        paths_to_clean = [
            'static/traversal_test.txt',
            'static/uploads/malicious.py',
            'static/uploads/traversal_test.txt',
            'static/uploads/valid.png'
        ]
        for path in paths_to_clean:
            if os.path.exists(path):
                os.remove(path)

    @patch('app.predict_disease')
    def test_path_traversal_prevention(self, mock_predict):
        mock_predict.return_value = ("cond", "summ", "sugg", "dis")

        # Malicious filename
        data = {
            'xray': (io.BytesIO(b"dummy data"), '../traversal_test.txt')
        }

        response = self.client.post('/predict', data=data, content_type='multipart/form-data')

        # Check if file was saved outside the upload folder - should be FALSE now
        file_outside_exists = os.path.exists('static/traversal_test.txt')
        self.assertFalse(file_outside_exists, "Vulnerability: File was still saved outside UPLOAD_FOLDER!")

        # secure_filename should have stripped the path
        file_inside_exists = os.path.exists('static/uploads/traversal_test.txt')
        # Wait, does the app allow .txt? No, ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
        # So it should actually return 400.
        self.assertEqual(response.status_code, 400)

    @patch('app.predict_disease')
    def test_unallowed_extension_rejected(self, mock_predict):
        mock_predict.return_value = ("cond", "summ", "sugg", "dis")

        # Malicious extension
        data = {
            'xray': (io.BytesIO(b"print('hello')"), 'malicious.py')
        }

        response = self.client.post('/predict', data=data, content_type='multipart/form-data')

        self.assertEqual(response.status_code, 400)
        self.assertFalse(os.path.exists('static/uploads/malicious.py'))

    @patch('app.predict_disease')
    def test_valid_upload_allowed(self, mock_predict):
        mock_predict.return_value = ("cond", "summ", "sugg", "dis")

        data = {
            'xray': (io.BytesIO(b"fake image data"), 'valid.png')
        }

        response = self.client.post('/predict', data=data, content_type='multipart/form-data')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(os.path.exists('static/uploads/valid.png'))

if __name__ == '__main__':
    unittest.main()
