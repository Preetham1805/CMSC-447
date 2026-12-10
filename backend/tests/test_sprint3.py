"""Sprint 3 API integration tests using real JWTs and isolated SQLite databases."""
import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from app.auth import hash_password, create_access_token
from app.models import User, ServiceRecord, AuditEvent

@pytest.fixture
def env(tmp_path):
    engine=create_engine(f'sqlite:///{tmp_path / "test.db"}',connect_args={'check_same_thread':False})
    @event.listens_for(engine,'connect')
    def fk(conn,_): conn.execute('PRAGMA foreign_keys=ON')
    Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine,expire_on_commit=False)
    with factory() as db:
        hashed=hash_password('TestPassword123!')
        users=[User(email=f'{r}@example.test',full_name=r,role=r,password_hash=hashed) for r in ('admin','staff','viewer')]
        db.add_all(users);db.commit()
        headers={u.role:{'Authorization':'Bearer '+create_access_token(u.id,u.role)} for u in users}
        ids={u.role:u.id for u in users}
    def override():
        with factory() as db: yield db
    app.dependency_overrides[get_db]=override
    client=TestClient(app)
    yield client,headers,ids,factory
    client.close();app.dependency_overrides.clear();engine.dispose()

def service(**kwargs):
    return dict(service_type='Food Support',units=5,served_at='2026-11-04T12:00:00Z',source='manual',**kwargs)

def story(): return dict(title='Fictional sample',theme='Food',narrative='An example narrative for integration testing.')

def test_real_login(env):
    c,h,_,_=env
    r=c.post('/api/auth/login',data={'username':' STAFF@example.test ','password':'TestPassword123!'})
    assert r.status_code==200
    assert c.get('/api/auth/me',headers={'Authorization':'Bearer '+r.json()['access_token']}).json()['role']=='staff'

def test_bad_login(env):
    c,*_=env
    assert c.post('/api/auth/login',data={'username':'staff@example.test','password':'bad'}).status_code==401

def test_missing_and_invalid_token(env):
    c,*_=env
    for endpoint in ['/api/services','/api/stories','/api/metrics/summary','/api/users']:
        assert c.get(endpoint).status_code==401
        assert c.get(endpoint,headers={'Authorization':'Bearer invalid'}).status_code==401

def test_service_update_preserves_hash(env):
    c,h,ids,f=env
    r=c.post('/api/services',json=service(student_reference='TEST-01'),headers=h['staff']);assert r.status_code==201
    rid=r.json()['id']
    with f() as db: before=db.get(ServiceRecord,rid).student_hash
    p=service();p['units']=9
    assert c.put(f'/api/services/{rid}',json=p,headers=h['staff']).json()['units']==9
    assert c.get('/api/metrics/summary',headers=h['viewer']).json()['total_units']==9
    with f() as db:
        row=db.get(ServiceRecord,rid);assert row.student_hash==before and row.updated_by==ids['staff']
        assert db.scalar(select(AuditEvent).where(AuditEvent.action=='service.update')) is not None

def test_service_deletion_permissions(env):
    c,h,_,_=env
    rid=c.post('/api/services',json=service(),headers=h['staff']).json()['id']
    for role in ['staff','viewer']: assert c.delete(f'/api/services/{rid}',headers=h[role]).status_code==403
    assert c.delete(f'/api/services/{rid}',headers=h['admin']).status_code==204
    assert c.get('/api/metrics/summary',headers=h['admin']).json()['total_interactions']==0

def test_viewer_update_denied(env):
    c,h,_,_=env
    rid=c.post('/api/services',json=service(),headers=h['staff']).json()['id']
    assert c.put(f'/api/services/{rid}',json=service(),headers=h['viewer']).status_code==403

def test_invalid_update_and_missing_record(env):
    c,h,_,_=env
    rid=c.post('/api/services',json=service(),headers=h['staff']).json()['id'];p=service();p['units']=0
    assert c.put(f'/api/services/{rid}',json=p,headers=h['staff']).status_code==422
    assert c.put('/api/services/9999',json=service(),headers=h['staff']).status_code==404
    assert c.delete('/api/services/9999',headers=h['admin']).status_code==404

def test_story_approval_and_visibility(env):
    c,h,ids,_=env
    r=c.post('/api/stories',json=story(),headers=h['staff']);assert r.status_code==201;sid=r.json()['id']
    assert not r.json()['approved']
    assert c.get('/api/stories',headers=h['viewer']).json()==[]
    assert c.patch(f'/api/stories/{sid}/approve',headers=h['staff']).status_code==403
    r=c.patch(f'/api/stories/{sid}/approve',headers=h['admin']);assert r.status_code==200
    assert r.json()['reviewed_by']==ids['admin'] and r.json()['reviewed_at']
    assert len(c.get('/api/stories',headers=h['viewer']).json())==1
    assert c.patch(f'/api/stories/{sid}/reject',headers=h['admin']).status_code==409

def test_story_reject(env):
    c,h,_,_=env
    sid=c.post('/api/stories',json=story(),headers=h['staff']).json()['id']
    assert c.patch(f'/api/stories/{sid}/reject',headers=h['viewer']).status_code==403
    r=c.patch(f'/api/stories/{sid}/reject',headers=h['admin']);assert r.status_code==200 and r.json()['rejected']
    assert not r.json()['approved'] and c.get('/api/stories',headers=h['viewer']).json()==[]
    assert c.patch(f'/api/stories/{sid}/approve',headers=h['admin']).status_code==409

def test_story_whitespace_and_viewer(env):
    c,h,_,_=env;p=story();p['title']='   '
    assert c.post('/api/stories',json=p,headers=h['staff']).status_code==422
    assert c.post('/api/stories',json=story(),headers=h['viewer']).status_code==403

def test_admin_submission_pending(env):
    c,h,_,_=env
    assert not c.post('/api/stories',json=story(),headers=h['admin']).json()['approved']

def test_admin_user_management(env):
    c,h,_,_=env
    for role in ['staff','viewer']: assert c.get('/api/users',headers=h[role]).status_code==403
    p={'email':'new@example.test','full_name':'New Staff','password':'TestPassword123!','role':'staff','is_active':True}
    r=c.post('/api/users',json=p,headers=h['admin']);assert r.status_code==201 and 'password_hash' not in r.json();uid=r.json()['id']
    assert c.post('/api/users',json=p,headers=h['admin']).status_code==409
    assert c.patch(f'/api/users/{uid}',json={'role':'viewer','is_active':False},headers=h['admin']).status_code==200
    assert c.post('/api/auth/login',data={'username':p['email'],'password':p['password']}).status_code==401

def test_self_demotion_and_role_change(env):
    c,h,ids,_=env
    assert c.patch(f'/api/users/{ids["admin"]}',json={'role':'viewer','is_active':True},headers=h['admin']).status_code==409
    assert c.patch(f'/api/users/{ids["staff"]}',json={'role':'viewer','is_active':True},headers=h['admin']).status_code==200
    assert c.post('/api/services',json=service(),headers=h['staff']).status_code==403

def test_service_pagination(env):
    c,h,_,_=env
    for i in range(3): assert c.post('/api/services',json=service(),headers=h['staff']).status_code==201
    first=c.get('/api/services?limit=2&offset=0',headers=h['viewer']).json()
    second=c.get('/api/services?limit=2&offset=2',headers=h['viewer']).json()
    assert len(first)==2 and len(second)==1 and not ({r['id'] for r in first}&{r['id'] for r in second})
