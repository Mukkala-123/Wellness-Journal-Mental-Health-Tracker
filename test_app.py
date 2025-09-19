#!/usr/bin/env python3
"""
Simple test script for the Wellness Journal application
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User, JournalEntry, MoodEntry, MentalHealthResource
from werkzeug.security import generate_password_hash

def test_database_creation():
    """Test database creation and basic functionality"""
    print("Testing database creation...")
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✓ Database tables created successfully")
        
        # Test user creation
        test_user = User(
            username='testuser',
            email='test@example.com',
            password_hash=generate_password_hash('testpassword')
        )
        db.session.add(test_user)
        db.session.commit()
        print("✓ Test user created successfully")
        
        # Test mood entry creation
        mood_entry = MoodEntry(
            user_id=test_user.id,
            mood_score=7,
            mood_emoji='😊',
            notes='Feeling good today!'
        )
        db.session.add(mood_entry)
        db.session.commit()
        print("✓ Test mood entry created successfully")
        
        # Test journal entry creation
        journal_entry = JournalEntry(
            user_id=test_user.id,
            title='Test Journal Entry',
            is_private=True
        )
        journal_entry.set_content('This is a test journal entry.')
        db.session.add(journal_entry)
        db.session.commit()
        print("✓ Test journal entry created successfully")
        
        # Test data retrieval
        user = User.query.filter_by(username='testuser').first()
        assert user is not None, "User not found"
        assert user.email == 'test@example.com', "User email mismatch"
        
        mood_entries = MoodEntry.query.filter_by(user_id=user.id).all()
        assert len(mood_entries) == 1, "Mood entry not found"
        assert mood_entries[0].mood_score == 7, "Mood score mismatch"
        
        journal_entries = JournalEntry.query.filter_by(user_id=user.id).all()
        assert len(journal_entries) == 1, "Journal entry not found"
        assert journal_entries[0].title == 'Test Journal Entry', "Journal title mismatch"
        assert journal_entries[0].get_content() == 'This is a test journal entry.', "Journal content mismatch"
        
        print("✓ All database tests passed!")
        
        # Clean up test data
        db.session.delete(journal_entry)
        db.session.delete(mood_entry)
        db.session.delete(user)
        db.session.commit()
        print("✓ Test data cleaned up")

def test_encryption():
    """Test encryption/decryption functionality"""
    print("\nTesting encryption...")
    
    with app.app_context():
        # Create a test journal entry
        test_entry = JournalEntry(
            user_id=1,
            title='Test Entry',
            is_private=True
        )
        
        # Test encryption
        test_content = "This is sensitive content that should be encrypted."
        test_entry.set_content(test_content)
        
        # Verify content is encrypted
        assert test_entry.content != test_content.encode(), "Content was not encrypted"
        print("✓ Content encryption working")
        
        # Test decryption
        decrypted_content = test_entry.get_content()
        assert decrypted_content == test_content, "Content decryption failed"
        print("✓ Content decryption working")

def test_app_routes():
    """Test basic app routes"""
    print("\nTesting application routes...")
    
    with app.test_client() as client:
        # Test home page
        response = client.get('/')
        assert response.status_code == 200, "Home page not accessible"
        print("✓ Home page accessible")
        
        # Test login page
        response = client.get('/login')
        assert response.status_code == 200, "Login page not accessible"
        print("✓ Login page accessible")
        
        # Test register page
        response = client.get('/register')
        assert response.status_code == 200, "Register page not accessible"
        print("✓ Register page accessible")
        
        # Test resources page (should redirect to login)
        response = client.get('/resources')
        assert response.status_code == 302, "Resources page should redirect when not logged in"
        print("✓ Resources page redirects when not logged in")

def main():
    """Run all tests"""
    print("Starting Wellness Journal Application Tests")
    print("=" * 50)
    
    try:
        test_database_creation()
        test_encryption()
        test_app_routes()
        
        print("\n" + "=" * 50)
        print("🎉 All tests passed successfully!")
        print("The Wellness Journal application is ready to use.")
        print("\nTo start the application, run: python app.py")
        print("Then visit: http://localhost:5000")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

