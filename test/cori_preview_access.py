"""Offline controls for the anonymous preview verifier."""
import sys
import unittest
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from verify_cori_hosted_preview import assert_denied

class Access(unittest.TestCase):
    def test_denial(self):
        paths={'index.html','cori-v1/model.part00'}
        for status in (401,403,200,206,302,404,500):
            calls=[]
            class Endpoint:
                def open(self,request,timeout):
                    calls.append(request)
                    if request.full_url.endswith('part00') and request.has_header('Range'):
                        if status in (200,206):
                            return BytesIO(b'leak')
                        raise HTTPError(request.full_url,status,'',{},BytesIO())
                    raise HTTPError(request.full_url,403,'',{},BytesIO())
            args=(Endpoint(),'https://preview.invalid/',paths)
            if status in (401,403):
                assert_denied(*args)
                self.assertEqual(len(calls),6)
            else:
                with self.assertRaises(RuntimeError):
                    assert_denied(*args)

if __name__=='__main__':
    unittest.main()
