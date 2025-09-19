from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import os
from cryptography.fernet import Fernet
import base64
import plotly
import plotly.graph_objs as go
import plotly.utils
import pandas as pd
import numpy as np
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///wellness_journal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Encryption key for sensitive data
ENCRYPTION_KEY = Fernet.generate_key()
cipher_suite = Fernet(ENCRYPTION_KEY)

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    journal_entries = db.relationship('JournalEntry', backref='user', lazy=True)
    mood_entries = db.relationship('MoodEntry', backref='user', lazy=True)
    reminders = db.relationship('Reminder', backref='user', lazy=True)

class JournalEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.Text, nullable=False)
    content = db.Column(db.LargeBinary, nullable=False)  # Encrypted content
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_private = db.Column(db.Boolean, default=True)
    
    def set_content(self, content):
        """Encrypt content before storing"""
        self.content = cipher_suite.encrypt(content.encode())
    
    def get_content(self):
        """Decrypt content when retrieving"""
        return cipher_suite.decrypt(self.content).decode()

class MoodEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    mood_score = db.Column(db.Integer, nullable=False)  # 1-10 scale
    mood_emoji = db.Column(db.String(10), nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
class Reminder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text)
    reminder_time = db.Column(db.Time, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MentalHealthResource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500))
    is_emergency = db.Column(db.Boolean, default=False)

    

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Motivational quotes database
MOTIVATIONAL_QUOTES = [
    "You are stronger than you know, and more capable than you imagine.",
    "Every small step towards wellness is a victory worth celebrating.",
    "It's okay to not be okay. What matters is that you're taking care of yourself.",
    "Your mental health is just as important as your physical health.",
    "Progress, not perfection. Every day is a new opportunity to grow.",
    "You deserve love, especially from yourself.",
    "Taking time for self-care is not selfish, it's necessary.",
    "Your feelings are valid, and it's okay to express them.",
    "Healing is not linear, and that's perfectly normal.",
    "You are worthy of happiness and peace."
]

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return redirect(url_for('dashboard'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get recent mood entries for the user
    recent_moods = MoodEntry.query.filter_by(user_id=current_user.id)\
        .order_by(MoodEntry.created_at.desc()).limit(7).all()
    
    # Get recent journal entries
    recent_journals = JournalEntry.query.filter_by(user_id=current_user.id)\
        .order_by(JournalEntry.created_at.desc()).limit(5).all()
    
    # Get today's mood if exists
    today = datetime.now().date()
    today_mood = MoodEntry.query.filter_by(user_id=current_user.id)\
        .filter(db.func.date(MoodEntry.created_at) == today).first()
    
    return render_template('dashboard.html', 
                         recent_moods=recent_moods,
                         recent_journals=recent_journals,
                         today_mood=today_mood,
                         quotes=MOTIVATIONAL_QUOTES)


@app.route('/mood-entry', methods=['GET', 'POST'])
@login_required
def mood_entry():
    if request.method == 'POST':
        mood_score = int(request.form['mood_score'])
        mood_emoji = request.form['mood_emoji']
        notes = request.form.get('notes', '')
        
        # Check if mood entry already exists for today
        today = datetime.now().date()
        existing_mood = MoodEntry.query.filter_by(user_id=current_user.id)\
            .filter(db.func.date(MoodEntry.created_at) == today).first()
        
        if existing_mood:
            existing_mood.mood_score = mood_score
            existing_mood.mood_emoji = mood_emoji
            existing_mood.notes = notes
        else:
            mood_entry = MoodEntry(
                user_id=current_user.id,
                mood_score=mood_score,
                mood_emoji=mood_emoji,
                notes=notes
            )
            db.session.add(mood_entry)
        
        db.session.commit()
        flash('Mood entry saved successfully!')
        return redirect(url_for('dashboard'))
    
    return render_template('mood_entry.html')

@app.route('/journal', methods=['GET', 'POST'])
@login_required
def journal():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        is_private = 'is_private' in request.form
        
        journal_entry = JournalEntry(
            user_id=current_user.id,
            title=title,
            is_private=is_private
        )
        journal_entry.set_content(content)
        
        db.session.add(journal_entry)
        db.session.commit()
        
        flash('Journal entry saved successfully!')
        return redirect(url_for('journal_list'))
    
    return render_template('journal.html')

@app.route('/journal-list')
@login_required
def journal_list():
    page = request.args.get('page', 1, type=int)
    entries = JournalEntry.query.filter_by(user_id=current_user.id)\
        .order_by(JournalEntry.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('journal_list.html', entries=entries)

@app.route('/mood-analytics')
@login_required
def mood_analytics():
    # Get mood data for the last 30 days
    thirty_days_ago = datetime.now() - timedelta(days=30)
    mood_data = MoodEntry.query.filter_by(user_id=current_user.id)\
        .filter(MoodEntry.created_at >= thirty_days_ago)\
        .order_by(MoodEntry.created_at).all()
    
    if not mood_data:
        return render_template('mood_analytics.html', 
                             mood_chart=None, 
                             mood_stats=None)
    
    # Prepare data for visualization
    dates = [entry.created_at.strftime('%Y-%m-%d') for entry in mood_data]
    scores = [entry.mood_score for entry in mood_data]
    
    # Create Plotly chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=scores,
        mode='lines+markers',
        name='Mood Score',
        line=dict(color='#4CAF50', width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title='Your Mood Over Time',
        xaxis_title='Date',
        yaxis_title='Mood Score (1-10)',
        yaxis=dict(range=[1, 10]),
        template='plotly_white',
        height=400
    )
    
    # Calculate statistics
    avg_mood = np.mean(scores)
    mood_trend = 'improving' if len(scores) > 1 and scores[-1] > scores[0] else 'declining' if len(scores) > 1 else 'stable'
    
    mood_stats = {
        'average': round(avg_mood, 1),
        'trend': mood_trend,
        'total_entries': len(scores),
        'highest': max(scores),
        'lowest': min(scores)
    }
    
    mood_chart = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    return render_template('mood_analytics.html', 
                         mood_chart=mood_chart, 
                         mood_stats=mood_stats)

@app.route('/export-journal/<int:entry_id>')
@login_required
def export_journal(entry_id):
    entry = JournalEntry.query.filter_by(id=entry_id, user_id=current_user.id).first()
    if not entry:
        flash('Journal entry not found')
        return redirect(url_for('journal_list'))
    
    # Create PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Add title
    title = Paragraph(f"<b>{entry.title}</b>", styles['Heading1'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Add date
    date_str = entry.created_at.strftime('%B %d, %Y at %I:%M %p')
    date_para = Paragraph(f"<i>Created: {date_str}</i>", styles['Normal'])
    story.append(date_para)
    story.append(Spacer(1, 20))
    
    # Add content
    content = entry.get_content()
    content_para = Paragraph(content, styles['Normal'])
    story.append(content_para)
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(buffer, as_attachment=True, 
                    download_name=f"journal_{entry.id}_{entry.created_at.strftime('%Y%m%d')}.pdf",
                    mimetype='application/pdf')

@app.route('/resources')
@login_required
def resources():
    resources = MentalHealthResource.query.all()
    return render_template('resources.html', resources=resources)

@app.route('/api/random-quote')
@login_required
def random_quote():
    quote = random.choice(MOTIVATIONAL_QUOTES)
    return jsonify({'quote': quote})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Ensure upload folder exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Add some sample mental health resources
        if not MentalHealthResource.query.first():
            resources = [
                MentalHealthResource(
                    title="National Suicide Prevention Lifeline",
                    description="24/7 crisis support and suicide prevention",
                    category="Crisis Support",
                    url="https://suicidepreventionlifeline.org",
                    is_emergency=True
                ),
                MentalHealthResource(
                    title="Crisis Text Line",
                    description="Text HOME to 741741 for 24/7 crisis support",
                    category="Crisis Support",
                    url="https://www.crisistextline.org",
                    is_emergency=True
                ),
                MentalHealthResource(
                    title="Mindfulness and Meditation Apps",
                    description="Apps like Headspace, Calm, and Insight Timer",
                    category="Self-Care",
                    url="https://www.headspace.com",
                    is_emergency=False
                ),
                MentalHealthResource(
                    title="Mental Health America",
                    description="Resources and screening tools for mental health",
                    category="General Resources",
                    url="https://www.mhanational.org",
                    is_emergency=False
                )
            ]
            
            for resource in resources:
                db.session.add(resource)
            db.session.commit()
    
    app.run(debug=True)

