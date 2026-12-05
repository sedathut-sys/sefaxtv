"""Exercise overload, late private output, verification and recovery with real wall-clock deadlines.
Synthetic tasks, not AI performance measurements."""
import json,pathlib,tempfile,threading,time,unittest
from deadline_guard import DeadlineGuard
class GuardTests(unittest.TestCase):
    def test_deadline_busy_recovery(self):
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td);source=root/'original.ts';source.write_bytes(b'original')
            late=root/'late.ts';fresh=root/'fresh.ts';gate=DeadlineGuard()
            entered=threading.Event();release=threading.Event();finished=threading.Event()
            def slow():
                entered.set();release.wait(5);late.write_bytes(b'late');finished.set();return {'test':'slow'}
            try:
                t=time.monotonic()
                first=gate.choose(source,late,t+.15,slow,lambda:True)
                elapsed=time.monotonic()-t
                self.assertTrue(entered.is_set());self.assertFalse(finished.is_set())
                self.assertEqual((first.mode,first.reason,first.path.read_bytes()),('original','deadline',b'original'))
                self.assertLess(elapsed,.65)
                def forbidden():raise AssertionError('busy job started')
                t=time.monotonic()
                second=gate.choose(source,fresh,t+1,forbidden,lambda:True)
                busy_elapsed=time.monotonic()-t
                self.assertEqual((second.mode,second.reason),('original','worker-busy'))
                self.assertLess(busy_elapsed,.25)
                release.set();self.assertTrue(finished.wait(2))
                # The job callback is finished; wait for its Future state, not for another AI job.
                end=time.monotonic()+2
                while not gate._job.done() and time.monotonic()<end:time.sleep(.005)
                self.assertTrue(gate._job.done())
                self.assertEqual(late.read_bytes(),b'late')
                self.assertEqual(first.path.read_bytes(),b'original')
                def fast():fresh.write_bytes(b'dub');return {'test':'fast'}
                third=gate.choose(source,fresh,time.monotonic()+1,fast,lambda:True)
                self.assertEqual((third.mode,third.reason,third.path.read_bytes()),('dub','ready',b'dub'))
                print('DEADLINE_RESULT',json.dumps({'deadline_fallback_ms':round(elapsed*1000,2),'busy_fallback_ms':round(busy_elapsed*1000,2),'late_result_ignored':True,'recovered':True}),flush=True)
            finally:release.set();gate.close()
    def test_invalid_and_exception(self):
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td);source=root/'original';source.write_bytes(b'original');target=root/'dub';gate=DeadlineGuard()
            try:
                def work():target.write_bytes(b'dub');return {}
                self.assertEqual(gate.choose(source,target,time.monotonic()+1,work,lambda:False).reason,'mux-check')
                def fail():raise ValueError('failure')
                self.assertEqual(gate.choose(source,target,time.monotonic()+1,fail,lambda:True).reason,'ValueError')
                self.assertEqual(gate.choose(source,target,time.monotonic()-1,fail,lambda:True).reason,'deadline')
                with self.assertRaises(ValueError):gate.choose(source,source,time.monotonic()+1,work,lambda:True)
            finally:gate.close()
if __name__=='__main__':unittest.main()
