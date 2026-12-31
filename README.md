# InterviewAce

[![InterviewAce](./docs/home.png)](https://www.youtube.com/watch?v=R9BvbU0fNgo)
InterviewAce is an AI-powered mock interview platform built with Flask and Google Gemini. It creates role-specific interview questions, conducts a conversational practice session, evaluates the candidate, and produces a structured performance report with a complete question-and-answer transcript. The application includes authentication, interview history, progress statistics, responsive layouts, and persistent light/dark themes.

#### Video Demo: [Watch InterviewAce on YouTube](https://youtu.be/R9BvbU0fNgo)

## Features

- Secure user registration, login, and logout
- Personalized interviews based on:
  - Target role
  - Experience level
  - Difficulty
  - Interview style
  - Number of questions
- AI-generated, non-repeating interview questions using Google Gemini
- Conversation-style interview room with question progress
- AI evaluation across four dimensions:
  - Technical knowledge
  - Communication
  - Problem solving
  - Confidence
- Overall score, strengths, growth areas, and recommendations
- Collapsible question-and-answer transcript in the report
- Dashboard with interview history and performance statistics
- Resume support for incomplete interviews
- Responsive design for desktop, tablet, and mobile
- Light and dark modes with saved browser preference
- Accessible form labels, navigation controls, and reduced-motion support

## Tech Stack

| Layer                | Technology                                         |
| -------------------- | -------------------------------------------------- |
| Backend              | Python, Flask                                      |
| Templates            | Jinja2                                             |
| UI                   | HTML, custom CSS, Bootstrap 5, Bootstrap Icons     |
| Client-side behavior | Vanilla JavaScript                                 |
| AI                   | Google Gemini (`gemini-2.5-flash` by default)      |
| Database             | SQLite by default, configurable through SQLAlchemy |
| ORM                  | Flask-SQLAlchemy                                   |
| Authentication       | Flask-Login, Werkzeug password hashing             |
| Database migrations  | Flask-Migrate, Alembic                             |
| Configuration        | python-dotenv                                      |

## Project Structure

```text
InterviewAce/
├── app/
│   ├── __init__.py                 # Flask application factory
│   ├── config.py                   # Environment-based configuration
│   ├── extensions.py               # Database, migrations, and login manager
│   ├── models.py                   # User, Interview, Message, and Report models
│   ├── routes/
│   │   ├── __init__.py             # Parent blueprint registration
│   │   ├── auth.py                 # Registration, login, and logout
│   │   ├── dashboard.py            # Statistics and interview history
│   │   ├── home.py                 # Public homepage
│   │   ├── interview.py            # Interview creation and Q&A flow
│   │   └── report.py               # Evaluation report and transcript
│   ├── services/
│   │   └── gemini.py               # Gemini question generation/evaluation
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css           # Design system and responsive themes
│   │   └── js/
│   │       └── interview.js        # Form state and theme switching
│   └── templates/
│       ├── base.html               # Shared navigation, footer, and assets
│       ├── index.html              # Landing page
│       ├── auth/                   # Login and registration views
│       ├── dashboard/              # User dashboard
│       ├── interview/              # Setup, room, and completion views
│       └── report/                 # Performance report view
├── docs/
│   └── home.png                    # Homepage preview used above
├── instance/                       # Local SQLite data (generated, ignored)
├── .env.example                    # Environment variable template
├── .gitignore                      # Files excluded from version control
├── requirements.txt                # Python dependencies
├── run.py                          # Development entry point
└── README.md
```

## Application Flow

```text
Register / Log in
        ↓
Dashboard
        ↓
Configure an interview
        ↓
Gemini generates the first question
        ↓
Candidate answers → Gemini generates the next question
        ↓
Interview reaches the selected question count
        ↓
Gemini evaluates the complete transcript
        ↓
Scores, feedback, recommendations, and transcript report
```

## Database Models

### `User`

Stores the candidate's name, email, and hashed password. A user can own multiple interviews.

### `Interview`

Stores the selected role, experience, difficulty, interview style, question count, skills, status, score, and timestamps.

### `Message`

Stores each AI question and user answer in an interview conversation.

### `Report`

Stores technical, communication, problem-solving, confidence, and overall scores, along with strengths, weaknesses, and recommendations. Each completed interview has one report.

## Routes

| Method        | Route                       | Purpose                               | Authentication |
| ------------- | --------------------------- | ------------------------------------- | -------------- |
| `GET`         | `/`                         | Public landing page                   | No             |
| `GET`, `POST` | `/auth/register`            | Create an account                     | No             |
| `GET`, `POST` | `/auth/login`               | Log in                                | No             |
| `GET`         | `/auth/logout`              | Log out                               | Yes            |
| `GET`         | `/dashboard/`               | View progress and interview history   | Yes            |
| `GET`, `POST` | `/interview/create`         | Configure and start an interview      | Yes            |
| `GET`, `POST` | `/interview/<id>`           | Continue the interview conversation   | Yes            |
| `GET`         | `/interview/<id>/completed` | Completion screen                     | Yes            |
| `GET`         | `/report/<id>`              | View scores, feedback, and transcript | Yes            |

Interview and report routes verify ownership, so users cannot access another user's sessions by changing an ID in the URL.

## Getting Started

### Prerequisites

- Python 3.10 or newer
- A [Google AI Studio](https://aistudio.google.com/) API key

### 1. Clone the repository

```bash
git clone https://github.com/as-ga/InterviewAce.git
cd InterviewAce
```

### 2. Create and activate a virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the provided environment template:

macOS/Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Then update `.env` with your own values:

```env
SECRET_KEY=replace-with-a-long-random-value
GEMINI_API_KEY=your-google-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
DATABASE_URL=sqlite:///interviewace.db
```

`GEMINI_MODEL` and `DATABASE_URL` are optional. The values above are the application defaults.

Generate a suitable secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit the `.env` file or expose API keys in source code. The repository's `.gitignore` already excludes `.env` and local database files.

### 5. Run the application

```bash
python run.py
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080) in your browser.

For Flask CLI development mode:

```bash
flask --app run.py run --debug
```

The application creates the configured database tables on startup when they do not already exist.

## Database Migrations

When a model changes, use Flask-Migrate instead of manually editing an existing database:

```bash
flask --app run.py db init
flask --app run.py db migrate -m "Describe the model change"
flask --app run.py db upgrade
```

Run `db init` only once. If the repository already contains a `migrations/` directory, start with `db migrate`.

## Theme Behavior

The application uses the operating system's color preference on the first visit. When the theme button is used, the selected `light` or `dark` value is saved in browser `localStorage` under `interviewace-theme` and restored before the page renders.

## Development Checks

Compile Python files:

```bash
python -m compileall -q app run.py
```

Validate the client-side JavaScript:

```bash
node --check app/static/js/interview.js
```

The project currently does not include an automated test suite. When adding backend features, consider adding route, model, authorization, and Gemini service tests with `pytest`.

## Troubleshooting

### Interview does not start

- Confirm that `GEMINI_API_KEY` exists in `.env`.
- Restart the Flask server after changing environment variables.
- Confirm that the selected Gemini model is available to your API key.

### Gemini returns an error

- Check the terminal for the API response.
- Verify API quota and network connectivity.
- Retry temporary server errors; report evaluation already retries Gemini server errors up to three times.

### Database errors after changing models

Create and apply a migration with `flask db migrate` and `flask db upgrade`. For disposable development data, the ignored SQLite database can be recreated instead.

### Styles or JavaScript appear outdated

Perform a hard refresh (`Ctrl+Shift+R` or `Cmd+Shift+R`) to clear cached static assets.

## Security Notes

- Passwords are hashed using Werkzeug and are never stored as plain text.
- Protected routes require Flask-Login authentication.
- Interview and report ownership is checked before data is displayed.
- Use a strong, unique `SECRET_KEY` in every deployed environment.
- Keep `.env`, the SQLite database, and API credentials out of version control.
- Set `debug=False` in production and deploy through a production WSGI server.

## Future Improvements

- Add CSRF protection to forms
- Add automated unit and integration tests
- Add custom roles and skill selection
- Add voice-based interview practice
- Export reports as PDF
- Add charts for performance trends across interviews
- Add pagination and search to interview history
- Add graceful UI handling for AI quota and network failures

## License

No license has been added yet. Add a `LICENSE` file before distributing or accepting external contributions.
