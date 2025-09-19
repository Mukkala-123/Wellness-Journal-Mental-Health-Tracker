# Wellness Journal & Mental Health Tracker

A comprehensive digital wellness journal designed to help users track their mental health, record daily emotions, and maintain a private space for self-reflection and growth.

## Features

### Frontend Features
- **Daily Mood Entry UI** with emoji selector and 1-10 scale rating
- **Rich Text Journal Editor** with formatting tools and emoji support
- **Mood Analytics Graph** showing trends over time with interactive charts
- **Motivational Quotes Carousel** with random quote generation
- **Reminder Notification UI** for daily check-ins
- **Audio Journal Recorder Mock** (UI ready for backend integration)
- **Privacy Toggle UI** for controlling entry visibility
- **Export to PDF** functionality with generated document preview
- **Responsive Design** optimized for all devices
- **Accessibility Features** for visually and cognitively challenged users

### Backend Features
- **Encrypted Data Storage** for all journal entries using Fernet encryption
- **User Authentication** with secure password hashing
- **Profile Management** with user registration and login
- **Notification Scheduling** system for reminders
- **Mental Health Resource Database** with crisis support information
- **Audio File Upload** service (ready for implementation)
- **RESTful API** endpoints for all functionality
- **Data Export** capabilities including PDF generation

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **UI Framework**: Bootstrap 5
- **Charts**: Plotly.js
- **Encryption**: Cryptography (Fernet)
- **PDF Generation**: ReportLab
- **Icons**: Font Awesome

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd wellness_journal
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///wellness_journal.db
   ```

5. **Initialize the database**
   ```bash
   python app.py
   ```
   The database will be created automatically on first run.

6. **Run the application**
   ```bash
   python app.py
   ```
   The application will be available at `http://localhost:5000`

## Usage

### Getting Started
1. **Register** for a new account or **login** with existing credentials
2. **Complete your first mood entry** using the emoji selector and 1-10 scale
3. **Write your first journal entry** using the rich text editor
4. **Explore your mood analytics** to see trends and patterns
5. **Access mental health resources** when needed

### Daily Workflow
1. **Morning**: Check in with your mood and add a quick entry
2. **Throughout the day**: Use the journal to record thoughts and experiences
3. **Evening**: Review your mood analytics and reflect on patterns
4. **Weekly**: Export journal entries as PDF for offline access

### Privacy & Security
- All journal entries are **encrypted** before storage
- **No data is shared** with third parties
- **Local storage** option for sensitive data
- **Privacy controls** for each entry
- **Secure authentication** with password hashing

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - User login
- `GET /logout` - User logout

### Journal Management
- `GET /journal` - Journal entry form
- `POST /journal` - Create new journal entry
- `GET /journal-list` - List all journal entries
- `GET /export-journal/<id>` - Export journal entry as PDF

### Mood Tracking
- `GET /mood-entry` - Mood entry form
- `POST /mood-entry` - Submit mood entry
- `GET /mood-analytics` - View mood analytics and charts

### Resources
- `GET /resources` - Mental health resources
- `GET /api/random-quote` - Get random motivational quote

## Database Schema

### Users Table
- `id` (Primary Key)
- `username` (Unique)
- `email` (Unique)
- `password_hash`
- `created_at`

### Journal Entries Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `title`
- `content` (Encrypted)
- `created_at`
- `updated_at`
- `is_private`

### Mood Entries Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `mood_score` (1-10)
- `mood_emoji`
- `notes`
- `created_at`

### Mental Health Resources Table
- `id` (Primary Key)
- `title`
- `description`
- `category`
- `url`
- `is_emergency`

## Security Features

- **Password Hashing**: Using Werkzeug's secure password hashing
- **Data Encryption**: All journal content encrypted with Fernet
- **SQL Injection Protection**: Using SQLAlchemy ORM
- **XSS Protection**: Input sanitization and output escaping
- **CSRF Protection**: Flask-WTF CSRF tokens
- **Session Security**: Secure session management

## Accessibility Features

- **Screen Reader Support**: ARIA labels and semantic HTML
- **Keyboard Navigation**: Full keyboard accessibility
- **High Contrast Mode**: CSS support for high contrast
- **Reduced Motion**: Respects user's motion preferences
- **Focus Management**: Clear focus indicators
- **Alternative Text**: Images have descriptive alt text

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

If you're experiencing a mental health crisis, please reach out for help:

- **National Suicide Prevention Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741
- **Emergency Services**: 911

## Acknowledgments

- Bootstrap for the UI framework
- Plotly for interactive charts
- Font Awesome for icons
- Flask community for excellent documentation
- Mental health advocates for inspiration and guidance

---

**Remember**: Your mental health matters. This tool is designed to support your wellness journey, but it's not a replacement for professional mental health care. If you're struggling, please reach out to a qualified mental health professional.

