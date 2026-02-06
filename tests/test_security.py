import unittest
from unittest.mock import patch, MagicMock
import os
import sys
import io

# Mocking heavy dependencies before importing app
sys.modules['torch'] = MagicMock()
sys.modules['torch.nn'] = MagicMock()
sys.modules['torchvision'] = MagicMock()
sys.modules['torchvision.models'] = MagicMock()
sys.modules['torchvision.transforms'] = MagicMock()
sys.modules['PIL'] = MagicMock()
sys.modules['PIL.Image'] = MagicMock()

# Now we can import app
from app import app

class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    @patch('app.predict_disease')
    def test_path_traversal_vulnerability_fixed(self, mock_predict):
        mock_predict.return_value = ("Normal", "No issues", "Keep it up", "None")

        # Patch os.path.join and FileStorage.save to avoid creating files
        with patch('app.os.path.join') as mock_join, \
             patch('werkzeug.datastructures.FileStorage.save') as mock_save:

            mock_join.return_value = 'static/uploads/malicious.py'

            # Simulate the POST request with a malicious filename
            self.client.post('/predict', data={
                'xray': (io.BytesIO(b"fake image data"), '../../malicious.py')
            }, content_type='multipart/form-data')

            # Find the call to os.path.join and check the filename
            found = False
            for call in mock_join.call_args_list:
                # We expect the filename to be sanitized to 'malicious.py'
                if 'malicious.py' in call.args:
                    found = True
                    # Ensure '..' is NOT in any of the arguments
                    for arg in call.args:
                        self.assertNotIn('..', arg, f"Argument {arg} should not contain '..'")

            self.assertTrue(found, "app.os.path.join should have been called with the sanitized filename")

if __name__ == '__main__':
    unittest.main()
