# WorkBench

WorkBench is a practical challenge platform for Computer Science and Engineering students. Students discover tasks by CSE domain or existing skills, learn missing prerequisites, submit evidence of their work, and receive structured feedback from professional demo accounts.

## Current prototype features

- Responsive discovery homepage with CSE domains and skill/challenge search
- Student sign-up and login with hashed passwords
- Separate student, professional and admin dashboards
- Student challenge submissions and approved-work portfolio
- Professional challenge publishing and submission review with score, decision and feedback
- CSRF protection on POST forms and role-based route checks
- `/docs` page describing the product, demo scope and disclosures

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Demo accounts

All demo accounts use password `workbench123`:

- Student: `student@workbench.demo`
- Professional: `professional@workbench.demo`
- Admin: `admin@workbench.demo`

Students can also create an account from the Sign up page. Professional and admin roles are not publicly self-assignable.

## Deployment

Use `gunicorn app:app` as the start command on a compatible host. Set a strong random `SECRET_KEY` environment variable before deployment. The app uses SQLite in `instance/workbench.db`; use persistent storage or a managed database if the host has an ephemeral filesystem. Do not enable Flask debug mode in production.

## Demo limitations

- Demo accounts, sample challenges and sample activity are fictional.
- Professional identity and organisation credential verification are **not implemented**. Only the seeded professional demo account can publish and review challenges.
- There is no external AI assistant. Search and student skill summaries use local challenge/submission data.
- Student progress is represented by submission/review states, not a detailed task checklist.
- This is a hackathon prototype, not a production-ready service.
- For cybersecurity challenges, students must use intentionally vulnerable training environments or systems they are explicitly authorised to test.

## AI and third-party disclosure

OpenAI ChatGPT assisted with restructuring the Flask routes, implementing role-specific templates, creating the responsive CSS design, adding student registration and search, and drafting documentation. Team members must inspect, understand, test and take responsibility for the final code before submission.

Third-party components used: Flask, Werkzeug (included with Flask), Python's SQLite interface, and Google Fonts for typography. No external AI API is connected to the running application.
