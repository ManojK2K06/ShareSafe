"""Run with the real local Linux engine and built image on Windows or macOS."""
import io,json,os,sys,tempfile,zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from sharesafe_engine.workspace import Workspaces
if os.environ.get('SHARESAFE_DOCKER_TEST')!='1':raise SystemExit('Set SHARESAFE_DOCKER_TEST=1 to run actual container checks.')
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder);source=root/'source';source.mkdir();(source/'main.py').write_text('API_KEY="fixture-secret-111"\nprint("public")\n')
    workspace=Workspaces(root/'storage')
    status=workspace.docker_status()
    if not status['ready']:raise SystemExit('Live container checks blocked. '+status['message'])
    def create():
        return workspace.create(workspace.prepare(str(source))['project_id'],True)['workspace_id']
    wid=create()
    os.environ['SHARESAFE_HOST_SECRET']='private-host-fixture'
    checks='''import os,socket,pathlib,json
assert os.geteuid()!=0
assert os.statvfs('/').f_flag & os.ST_RDONLY
assert 'SHARESAFE_HOST_SECRET' not in os.environ
assert not pathlib.Path('/var/run/docker.sock').exists()
assert not pathlib.Path(SOURCE).exists()
assert list(pathlib.Path('/sys/class/net').iterdir())==[pathlib.Path('/sys/class/net/lo')]
status=pathlib.Path('/proc/self/status').read_text()
assert 'CapEff:\\t0000000000000000' in status
assert 'NoNewPrivs:\\t1' in status
try:
 socket.create_connection(('1.1.1.1',443),timeout=1)
except OSError: pass
else: raise AssertionError('Network escaped')
pathlib.Path('/workspace/public.txt').write_text('verified public output')
print(json.dumps({'passed':True,'checks':9}))
'''.replace('SOURCE',repr(str(source)))
    result=workspace.run(wid,['python','-c',checks]);assert result['exit_code']==0,result;assert result['verification']['passed'],result
    assert json.loads(result['output'])['passed']
    assert (workspace.root/wid/'public.txt').read_text()=='verified public output'
    concurrent_ids=[wid,create(),create()]
    def run_job(workspace_id):
        job=workspace.run(workspace_id,['python','-c',"from pathlib import Path; Path('result.txt').write_text('Public result'); print('done')"])
        assert job['exit_code']==0 and job['output'].strip()=='done' and job['verification']['passed'],job
    with ThreadPoolExecutor(max_workers=3) as pool:
        for _ in range(4):list(pool.map(run_job,concurrent_ids))
    for workspace_id in concurrent_ids:
        archive,_=workspace.export(workspace_id,True)
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            assert files.read('agent-workspace/result.txt')==b'Public result'
    for _ in range(4):
        flood=workspace.run(wid,['python','-c',"print('A'*100000)"])
        assert flood['exit_code']!=0 and 'Output limit exceeded' in flood['output'] and len(flood['output'])<25000
        assert flood['verification']['passed']
    failed=workspace.run(wid,['python','-c','raise SystemExit(7)'])
    assert failed['exit_code']==7 and failed['verification']['passed']
    assert not (source/'result.txt').exists() and not (source/'public.txt').exists()
    assert (source/'main.py').read_text().startswith('API_KEY="fixture-secret-111"')
    print(json.dumps({'isolation_checks':'passed','concurrent_jobs':12,'workspaces':3,
                      'output_limit':'passed','exit_status':'passed','source_preserved':True},indent=2))
