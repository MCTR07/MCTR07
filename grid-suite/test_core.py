import tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
import core as c

class Tests(unittest.TestCase):
    def test_terminal(self):
        self.assertEqual(c.suggest('git status')[0],'Git status')
        self.assertEqual(c.suggest('unknown'),(None,[]))
        self.assertIn('EXIT 0',c.command([c.sys.executable,'-c','print(42)']))
    def test_stack(self):
        graph={'a':{'version':'1','requires':[{'name':'b','requirement':'b>=2'}]},'b':{'version':'2','requires':[]}}
        self.assertIn('b>=2',c.stack_report(graph,'a'));self.assertIn('a',c.stack_report(graph,'b'))
    def test_memory_guard(self):
        docs=[('a.py','password = "example-secret"\ntraining model accuracy'),('b.txt','unrelated note')]
        self.assertEqual(c.retrieve(docs,'training model')[0][0],'a.py')
        self.assertEqual(c.scan(docs)[0],('a.py',1,'Possible embedded credential'))
    def test_lab(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db';c.add_experiment('A','M','D','{}','{"acc":0.8}',p);c.add_experiment('B','M','D','{}','{"acc":0.9}',p)
            self.assertEqual(c.compare(c.experiments(p),'acc')[0][1],'B')
            with self.assertRaises(ValueError):c.numeric_metrics('{"acc":NaN}')
    def test_watch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'
            with patch('core.probe',return_value=(200,3.5)):self.assertEqual(c.record_check('http://localhost',p),(200,3.5))
            self.assertEqual(c.check_history(p)[0][1],200)
        with self.assertRaises(ValueError):c.probe('file:///tmp/a')
    def test_docker(self):
        with patch('core.command',return_value='ok') as run:
            self.assertEqual(c.docker('logs','demo'),'ok');self.assertEqual(run.call_args.args[0],['docker','logs','--tail','100','--','demo'])
        with self.assertRaises(ValueError):c.docker('stop','--all')
    def test_hub(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'app.py';f.write_text('print(1)');p=Path(d)/'db'
            c.set_launcher('GIT',f,p);self.assertEqual(c.launchers(p)['GIT'],str(f.resolve()))
    def test_folder(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'a.md').write_text('text');(p/'.secret.txt').write_text('hidden');(p/'node_modules').mkdir();(p/'node_modules'/'b.txt').write_text('skip')
            self.assertEqual(list(c.documents(p)),[('a.md','text')])
if __name__=='__main__':unittest.main()
