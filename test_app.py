import tempfile
import unittest
from pathlib import Path
from app import create_app
class SearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.client = create_app(str(Path(self.tmp.name)/'test.db')).test_client()
    def tearDown(self):
        self.tmp.cleanup()
    def test_document_lifecycle(self):
        response = self.client.post('/api/documents',json={'title':'Kafka','body':'Consumers should retry processing safely'})
        self.assertEqual(response.status_code,201)
        doc_id = response.json['id']
        self.assertEqual(self.client.get('/api/search?q=retry').json[0]['id'],doc_id)
        self.assertEqual(self.client.put(f'/api/documents/{doc_id}',json={'title':'Queue','body':'Idempotency'}).status_code,200)
        self.assertEqual(self.client.get('/api/search?q=retry').json,[])
        self.assertEqual(self.client.get('/api/search?q=idempotency').json[0]['id'],doc_id)
        self.assertEqual(self.client.delete(f'/api/documents/{doc_id}').status_code,204)
        self.assertEqual(self.client.get('/api/documents').json,[])
        self.assertEqual(self.client.get('/api/search?q=idempotency').json,[])
    def test_validation(self):
        self.assertEqual(self.client.post('/api/documents',json={'title':'','body':'a'}).status_code,400)
        self.assertEqual(self.client.delete('/api/documents/123').status_code,404)
    def test_empty_search(self):
        self.assertEqual(self.client.get('/api/search?q=!!!').json,[])
if __name__=='__main__':
    unittest.main()

