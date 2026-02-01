import unittest
from unittest.mock import patch, MagicMock
import sys, os, io, shutil, tempfile

# Mock heavy dependencies
mock_torch = MagicMock()
sys.modules.update({
    'torch': mock_torch, 'torch.nn': mock_torch.nn,
    'torchvision': MagicMock(), 'torchvision.models': MagicMock(),
    'torchvision.transforms': MagicMock()
})

from app import app

class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        app.config.update({'TESTING': True, 'UPLOAD_FOLDER': self.test_dir})
        self.client = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    @patch('app.predict_disease')
    def test_path_traversal_prevention(self, mock_predict):
        mock_predict.return_value = ("test",) * 4
        data = {'xray': (io.BytesIO(b"data"), '../../evil.png')}
        response = self.client.post('/predict', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(os.path.exists(os.path.join(self.test_dir, '../../evil.png')))
        self.assertTrue(os.path.exists(os.path.join(self.test_dir, 'evil.png')))

    def test_file_extensions(self):
        # Valid
        for ext in ['png', 'jpg', 'jpeg']:
            with patch('app.predict_disease') as mp:
                mp.return_value = ("test",) * 4
                resp = self.client.post('/predict', data={'xray': (io.BytesIO(b"d"), f't.{ext}')}, content_type='multipart/form-data')
                self.assertEqual(resp.status_code, 200)
        # Invalid
        for ext in ['py', 'sh', 'exe']:
            resp = self.client.post('/predict', data={'xray': (io.BytesIO(b"d"), f't.{ext}')}, content_type='multipart/form-data')
            self.assertEqual(resp.status_code, 400)

    def test_no_file(self):
        self.assertEqual(self.client.post('/predict', data={}).status_code, 400)

if __name__ == '__main__':
    unittest.main()
