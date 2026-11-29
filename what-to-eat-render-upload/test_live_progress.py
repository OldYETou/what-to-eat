"""Offline integration tests: real SSE HTTP connection, temporary DB, no model API."""
import json,socket,tempfile,threading,time,unittest
from pathlib import Path
from unittest.mock import patch
import httpx,uvicorn
from webapp.app import create_app

class LiveProgressTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.release=threading.Event();self.called=threading.Event()
        def model(messages):
            self.called.set();self.release.wait(8)
            return {},'unchecked-secret-invalid-output',0
        self.app=create_app(Path(self.tmp.name)/'test.sqlite3',model,cooldown=0)
        self.sock=socket.socket();self.sock.bind(('127.0.0.1',0))
        port=self.sock.getsockname()[1]
        self.server=uvicorn.Server(uvicorn.Config(self.app,log_level='error'))
        self.thread=threading.Thread(target=self.server.run,kwargs={'sockets':[self.sock]},daemon=True);self.thread.start()
        for _ in range(200):
            if self.server.started:break
            time.sleep(.01)
        self.a=httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=10)
        self.b=httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=10)
        for client,name in [(self.a,'alice'),(self.b,'bob')]:
            r=client.post('/api/register',json={'username':name,'password':'TestPassword2026!'})
            self.assertEqual(r.status_code,200,r.text);client.headers['X-CSRF-Token']=r.json()['csrf']
    def tearDown(self):
        self.release.set();self.a.close();self.b.close();self.server.should_exit=True;self.thread.join(10)
        self.app.state.pool.shutdown(wait=True,cancel_futures=True);self.sock.close();self.tmp.cleanup()
    def test_live_frame_before_model_returns_and_rejected_content_stays_private(self):
        jid=self.a.post('/api/recommendations',json={}).json()['job_id']
        self.assertTrue(self.called.wait(3))
        self.assertEqual(self.b.get(f'/api/jobs/{jid}/events').status_code,404)
        with self.a.stream('GET',f'/api/jobs/{jid}/events') as response:
            self.assertIn('text/event-stream',response.headers['content-type'])
            lines=response.iter_lines();self.assertEqual(next(lines),'event: progress')
            first=json.loads(next(lines).removeprefix('data: '))
            self.assertEqual(first['progress']['stage'],'generating')
            self.assertGreaterEqual(first['elapsed_seconds'],0)
            self.assertLess(first['elapsed_seconds'],5)
            self.assertNotIn('result',first);self.assertFalse(self.release.is_set())
            running=self.a.get(f'/api/jobs/{jid}').json()
            self.assertLess(running['elapsed_seconds'],5)
            self.assertEqual(running['status'],'running');self.assertIsNone(running['result'])
            self.release.set();rest='\n'.join(lines)
            self.assertIn('event: complete',rest);self.assertIn('"status": "failed"',rest)
            self.assertNotIn('unchecked-secret',rest)
        final=self.a.get(f'/api/jobs/{jid}').json();self.assertIsNone(final['result'])
    def test_group_member_can_follow_another_members_job(self):
        room=self.a.post('/api/rooms',json={}).json();rid=room['id']
        self.b.post('/api/rooms/join',json={'code':room['code']})
        for c in (self.a,self.b):c.post(f'/api/rooms/{rid}/submit',json={})
        jid=self.b.post(f'/api/rooms/{rid}/generate',json={}).json()['job_id']
        self.assertTrue(self.called.wait(3))
        with self.a.stream('GET',f'/api/jobs/{jid}/events') as r:
            lines=r.iter_lines();self.assertEqual(next(lines),'event: progress');next(lines)
            self.release.set();self.assertIn('event: complete','\n'.join(lines))
    def test_checked_result_is_published_only_after_final_validation(self):
        def checked(inp,invoke,on_progress):
            on_progress('checking');self.called.set();self.release.wait(8)
            return dict(status='checked',result={'status':'cannot_recommend','mode':inp['mode'],'options':[],'message':'checked result'},attempts=[])
        with patch('webapp.app.generate_meal',side_effect=checked):
            jid=self.a.post('/api/recommendations',json={}).json()['job_id'];self.assertTrue(self.called.wait(3))
            with self.a.stream('GET',f'/api/jobs/{jid}/events') as r:
                lines=r.iter_lines();self.assertEqual(next(lines),'event: progress')
                self.assertNotIn('result',json.loads(next(lines).removeprefix('data: ')))
                self.release.set();rest='\n'.join(lines)
                self.assertIn('event: complete',rest);self.assertIn('checked result',rest)
    def test_requirements_changed_mid_generation_never_publish_old_result(self):
        def checked(inp,invoke,on_progress):
            on_progress('checking');self.called.set();self.release.wait(8)
            return dict(status='checked',result={'status':'cannot_recommend','options':[],'message':'old result'},attempts=[])
        with patch('webapp.app.generate_meal',side_effect=checked):
            jid=self.a.post('/api/recommendations',json={}).json()['job_id'];self.assertTrue(self.called.wait(3))
            self.a.put('/api/profile',json={'likes':['牛肉']})
            with self.a.stream('GET',f'/api/jobs/{jid}/events') as r:
                lines=r.iter_lines();next(lines);next(lines);self.release.set();rest='\n'.join(lines)
                self.assertIn('"status": "stale"',rest);self.assertNotIn('old result',rest)
    def test_leaving_room_revokes_stream_access(self):
        room=self.a.post('/api/rooms',json={}).json();rid=room['id']
        self.b.post('/api/rooms/join',json={'code':room['code']})
        for c in (self.a,self.b):c.post(f'/api/rooms/{rid}/submit',json={})
        jid=self.a.post(f'/api/rooms/{rid}/generate',json={}).json()['job_id'];self.assertTrue(self.called.wait(3))
        with self.b.stream('GET',f'/api/jobs/{jid}/events') as r:
            lines=r.iter_lines();next(lines);next(lines)
            self.b.post(f'/api/rooms/{rid}/leave',json={})
            self.assertIn('event: access_lost','\n'.join(lines))

if __name__=='__main__':unittest.main()
