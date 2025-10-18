import pytest
import json
from app import create_app, db
from app.models.task import Task
from app.models.comment import Comment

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

@pytest.fixture
def sample_task(app):
    """Create a sample task for testing."""
    with app.app_context():
        task = Task(title='Test Task', description='Test Description', status='pending')
        db.session.add(task)
        db.session.commit()
        # Return just the ID to avoid session issues
        task_id = task.id
        db.session.expunge(task)  # Remove from session
        return task_id

class TestCommentAPI:
    """Test Comment CRUD operations."""
    
    def test_create_comment_success(self, client, sample_task):
        """Test creating a comment successfully."""
        response = client.post(f'/api/tasks/{sample_task}/comments',
                              data=json.dumps({
                                  'content': 'Test comment content',
                                  'author': 'Better Development'
                              }),
                              content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['content'] == 'Test comment content'
        assert data['author'] == 'Better Development'
        assert data['task_id'] == sample_task
        assert 'id' in data
        assert 'created_at' in data
        assert 'updated_at' in data

    def test_create_comment_missing_content(self, client, sample_task):
        """Test creating comment with missing content."""
        response = client.post(f'/api/tasks/{sample_task}/comments',
                              data=json.dumps({'author': 'Test User'}),
                              content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Content is required' in data['error']

    def test_create_comment_invalid_task(self, client):
        """Test creating comment for non-existent task."""
        response = client.post('/api/tasks/999/comments',
                              data=json.dumps({
                                  'content': 'Test comment',
                                  'author': 'Test User'
                              }),
                              content_type='application/json')
        
        assert response.status_code == 404

    def test_get_comments_for_task(self, client, sample_task):
        """Test getting all comments for a task."""
        # Create test comments
        with client.application.app_context():
            comment1 = Comment(content='First comment', author='User 1', task_id=sample_task)
            comment2 = Comment(content='Second comment', author='User 2', task_id=sample_task)
            db.session.add(comment1)
            db.session.add(comment2)
            db.session.commit()
        
        response = client.get(f'/api/tasks/{sample_task}/comments')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 2
        # Comments should be ordered by created_at desc (newest first)
        assert data[0]['content'] == 'Second comment'
        assert data[1]['content'] == 'First comment'

    def test_get_comments_empty_task(self, client, sample_task):
        """Test getting comments for task with no comments."""
        response = client.get(f'/api/tasks/{sample_task}/comments')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 0

    def test_update_comment_success(self, client, sample_task):
        """Test updating a comment successfully."""
        # Create a comment first
        with client.application.app_context():
            comment = Comment(content='Original content', author='Original Author', task_id=sample_task)
            db.session.add(comment)
            db.session.commit()
            comment_id = comment.id
        
        # Update the comment
        response = client.put(f'/api/comments/{comment_id}',
                             data=json.dumps({
                                 'content': 'Updated content',
                                 'author': 'Better Development'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['content'] == 'Updated content'
        assert data['author'] == 'Better Development'
        assert data['id'] == comment_id

    def test_update_comment_partial(self, client, sample_task):
        """Test updating only part of a comment."""
        # Create a comment first
        with client.application.app_context():
            comment = Comment(content='Original content', author='Original Author', task_id=sample_task)
            db.session.add(comment)
            db.session.commit()
            comment_id = comment.id
        
        # Update only the content
        response = client.put(f'/api/comments/{comment_id}',
                             data=json.dumps({'content': 'Only content updated'}),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['content'] == 'Only content updated'
        assert data['author'] == 'Original Author'  # Should remain unchanged

    def test_update_comment_not_found(self, client):
        """Test updating non-existent comment."""
        response = client.put('/api/comments/999',
                             data=json.dumps({'content': 'Updated content'}),
                             content_type='application/json')
        
        assert response.status_code == 404

    def test_delete_comment_success(self, client, sample_task):
        """Test deleting a comment successfully."""
        # Create a comment first
        with client.application.app_context():
            comment = Comment(content='To be deleted', author='Test User', task_id=sample_task)
            db.session.add(comment)
            db.session.commit()
            comment_id = comment.id
        
        # Delete the comment
        response = client.delete(f'/api/comments/{comment_id}')
        assert response.status_code == 204
        
        # Verify comment is deleted
        with client.application.app_context():
            deleted_comment = Comment.query.get(comment_id)
            assert deleted_comment is None

    def test_delete_comment_not_found(self, client):
        """Test deleting non-existent comment."""
        response = client.delete('/api/comments/999')
        assert response.status_code == 404

    def test_comment_task_relationship(self, client, sample_task):
        """Test that comments are properly linked to tasks."""
        # Create comment
        response = client.post(f'/api/tasks/{sample_task}/comments',
                              data=json.dumps({
                                  'content': 'Relationship test',
                                  'author': 'Better Development'
                              }),
                              content_type='application/json')
        
        assert response.status_code == 201
        comment_data = json.loads(response.data)
        
        # Verify task shows the comment count
        task_response = client.get(f'/api/tasks/{sample_task}')
        task_data = json.loads(task_response.data)
        assert task_data['comments_count'] == 1
