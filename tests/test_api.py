import base64
import json
import sys
import tempfile
import threading
import unittest
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener
from http.server import ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import server as app

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(); cls.old_db=app.DB_PATH; app.DB_PATH=Path(cls.temp.name)/'test.sqlite3'; app.initialize_db()
        cls.http=ThreadingHTTPServer(('127.0.0.1',0),app.Handler); cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True); cls.thread.start(); cls.base=f'http://127.0.0.1:{cls.http.server_address[1]}'
    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown(); cls.http.server_close(); cls.thread.join(timeout=3); app.DB_PATH=cls.old_db; cls.temp.cleanup()
    def setUp(self): self.opener=build_opener(HTTPCookieProcessor(CookieJar()))
    def post(self,path,data):
        req=Request(self.base+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'},method='POST')
        try:
            with self.opener.open(req) as res:return res.status,json.loads(res.read())
        except HTTPError as e:return e.code,json.loads(e.read())
    def get(self,path):
        try:
            with self.opener.open(self.base+path) as res:return res.status,json.loads(res.read())
        except HTTPError as e:return e.code,json.loads(e.read())
    def test_json_response_handles_client_disconnect(self):
        class DisconnectedWriter:
            def write(self, _payload):
                raise BrokenPipeError("client disconnected")

        handler = object.__new__(app.Handler)
        handler.send_response = lambda *_args, **_kwargs: None
        handler.send_header = lambda *_args, **_kwargs: None
        handler.end_headers = lambda: None
        handler.wfile = DisconnectedWriter()
        handler.close_connection = False

        handler.json_response(200, {"ok": True})
        self.assertTrue(handler.close_connection)

    def test_health_and_unauthenticated_profile(self):
        self.assertEqual(self.get('/api/health')[0],200); self.assertEqual(self.get('/api/me')[0],401)
    def test_guest_identity_and_plan(self):
        code,r=self.post('/api/guest',{}); self.assertEqual(code,200); self.assertEqual(r['user']['display_name'],'Mohammad Tashfeen')
        code,r=self.post('/api/plan',{'width':8,'height':5,'start':[0,0],'goal':[7,4],'obstacles':[]}); self.assertEqual(code,200); self.assertTrue(r['found']); self.assertEqual(r['path_length'],11)
        self.assertEqual(self.get('/api/me')[1]['user']['display_name'],'Mohammad Tashfeen')
    def test_guest_cannot_mutate_profile(self):
        self.post('/api/guest',{}); self.assertEqual(self.post('/api/profile',{'display_name':'Guest Edited'})[0],403)
    def test_plan_validation(self):
        self.post('/api/guest',{}); code,r=self.post('/api/plan',{'width':8,'height':5,'start':[-1,0],'goal':[7,4],'obstacles':[]}); self.assertEqual(code,200); self.assertFalse(r['found'])
    def test_signup_profile_settings_and_logout(self):
        code,r=self.post('/api/signup',{'display_name':'Demo User','email':'demo@example.test','password':'secure-demo-pass'}); self.assertEqual(code,200)
        self.assertEqual(self.post('/api/profile',{'display_name':'Demo Navigator'})[0],200)
        self.assertEqual(self.get('/api/me')[1]['user']['display_name'],'Demo Navigator')
        self.assertEqual(self.post('/api/settings',{'settings':{'reduce_motion':True}})[0],200)
        self.assertEqual(self.post('/api/logout',{})[0],200); self.assertEqual(self.get('/api/me')[0],401)
    def test_duplicate_and_invalid_account_data(self):
        self.assertEqual(self.post('/api/signup',{'display_name':'Demo','email':'repeat@example.test','password':'secure-demo-pass'})[0],200)
        self.assertEqual(self.post('/api/signup',{'display_name':'Demo','email':'repeat@example.test','password':'secure-demo-pass'})[0],409)
        self.assertEqual(self.post('/api/signup',{'display_name':'D','email':'bad','password':'x'})[0],400)
    def test_login_success_and_failure(self):
        self.post('/api/signup',{'display_name':'Login Test','email':'login@example.test','password':'secure-demo-pass'}); self.post('/api/logout',{})
        self.assertEqual(self.post('/api/login',{'email':'login@example.test','password':'wrong-password'})[0],401)
        self.assertEqual(self.post('/api/login',{'email':'login@example.test','password':'secure-demo-pass'})[0],200)
    def test_vision_segmentation_when_opencv_available(self):
        try:import cv2,numpy as np
        except ImportError:self.skipTest('Optional OpenCV is not installed')
        self.post('/api/guest',{}); im=np.full((100,140,3),245,dtype=np.uint8); im[20:65,25:70]=20; ok,data=cv2.imencode('.png',im); self.assertTrue(ok)
        uri='data:image/png;base64,'+base64.b64encode(data.tobytes()).decode(); code,r=self.post('/api/vision/analyze',{'image':uri,'threshold':100})
        self.assertEqual(code,200); self.assertEqual(len(r['detections']),1); self.assertEqual(r['detections'][0]['bbox'][:2],[25,20])

if __name__=='__main__': unittest.main()
