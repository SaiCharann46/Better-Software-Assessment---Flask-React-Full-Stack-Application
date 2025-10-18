import pytest
import json
from app import create_app, db
from app.models.task import Task

@pytest.fixture
def app():
    """Create application for testing."""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()

class TestTaskAPI:
    """Test Task CRUD operations."""
    
    def test_get_tasks_empty(self, client):
        """Test getting tasks when none exist."""
        response = client.get('/api/tasks')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 0

    def test_create_task_success(self, client):
        """Test creating a task successfully."""
        response = client.post('/api/tasks',
                              data=json.dumps({
                                  'title': 'Test Task',
                                  'description': 'Test Description',
                                  'status': 'pending'
                              }),
                              content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == 'Test Task'
        assert data['description'] == 'Test Description'
        assert data['status'] == 'pending'
        assert data['comments_count'] == 0
        assert 'id' in data
        assert 'created_at' in data
        assert 'updated_at' in data

    def test_create_task_minimal(self, client):
        """Test creating task with only title."""
        response = client.post('/api/tasks',
                              data=json.dumps({'title': 'Minimal Task'}),
                              content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == 'Minimal Task'
        assert data['description'] == ''
        assert data['status'] == 'pending'

    def test_create_task_missing_title(self, client):
        """Test creating task without title."""
        response = client.post('/api/tasks',
                              data=json.dumps({'description': 'No title'}),
                              content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Title is required' in data['error']

    def test_get_tasks_with_data(self, client):
        """Test getting tasks when they exist."""
        # Create test tasks
        with client.application.app_context():
            task1 = Task(title='First Task', description='First Description')
            task2 = Task(title='Second Task', description='Second Description')
            db.session.add(task1)
            db.session.add(task2)
            db.session.commit()
        
        response = client.get('/api/tasks')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 2
        # Tasks should be ordered by created_at desc (newest first)
        assert data[0]['title'] == 'Second Task'
        assert data[1]['title'] == 'First Task'

    def test_get_task_by_id(self, client):
        """Test getting a specific task by ID."""
        # Create a test task
        with client.application.app_context():
            task = Task(title='Specific Task', description='Specific Description')
            db.session.add(task)
            db.session.commit()
            task_id = task.id
        
        response = client.get(f'/api/tasks/{task_id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['title'] == 'Specific Task'
        assert data['description'] == 'Specific Description'
        assert data['id'] == task_id

    def test_get_task_not_found(self, client):
        """Test getting non-existent task."""
        response = client.get('/api/tasks/999')
        assert response.status_code == 404

    def test_update_task_success(self, client):
        """Test updating a task successfully."""
        # Create a test task
        with client.application.app_context():
            task = Task(title='Original Title', description='Original Description', status='pending')
            db.session.add(task)
            db.session.commit()
            task_id = task.id
        
        # Update the task
        response = client.put(f'/api/tasks/{task_id}',
                             data=json.dumps({
                                 'title': 'Updated Title',
                                 'description': 'Updated Description',
                                 'status': 'completed'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Updated Title'
        assert data['description'] == 'Updated Description'
        assert data['status'] == 'completed'
        assert data['id'] == task_id

    def test_update_task_partial(self, client):
        """Test updating only some fields of a task."""
        # Create a test task
        with client.application.app_context():
            task = Task(title='Original Title', description='Original Description', status='pending')
            db.session.add(task)
            db.session.commit()
            task_id = task.id
        
        # Update only the status
        response = client.put(f'/api/tasks/{task_id}',
                             data=json.dumps({'status': 'in_progress'}),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Original Title'  # Should remain unchanged
        assert data['description'] == 'Original Description'  # Should remain unchanged
        assert data['status'] == 'in_progress'  # Should be updated

    def test_update_task_not_found(self, client):
        """Test updating non-existent task."""
        response = client.put('/api/tasks/999',
                             data=json.dumps({'title': 'Updated Title'}),
                             content_type='application/json')
        
        assert response.status_code == 404

    def test_delete_task_success(self, client):
        """Test deleting a task successfully."""
        # Create a test task
        with client.application.app_context():
            task = Task(title='To be deleted', description='Delete me')
            db.session.add(task)
            db.session.commit()
            task_id = task.id
        
        # Delete the task
        response = client.delete(f'/api/tasks/{task_id}')
        assert response.status_code == 204
        
        # Verify task is deleted
        with client.application.app_context():
            deleted_task = Task.query.get(task_id)
            assert deleted_task is None

    def test_delete_task_not_found(self, client):
        """Test deleting non-existent task."""
        response = client.delete('/api/tasks/999')
        assert response.status_code == 404
