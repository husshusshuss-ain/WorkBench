# WorkBench repeatable demo test plan

## Start the app

1. Install dependencies with `pip install -r requirements.txt`.
2. Run `python app.py` from the project folder.
3. Open `http://127.0.0.1:5000`.

## Test cases

| ID | Account / action | Expected result |
|---|---|---|
| T01 | Open `/` while signed out | Explore page loads with Log in and Sign up actions. |
| T02 | Search `Figma` | UI/UX challenge appears in the results. |
| T03 | Open `/login` | Login form and demo credentials are visible. |
| T04 | Create a student account at `/register` | Student account is created and redirected to student workspace. |
| T05 | Log in as `student@workbench.demo` / `workbench123` | Student workspace shows submissions, skill shelf and portfolio navigation. |
| T06 | Open a challenge as student and submit a valid HTTPS project link plus explanation | Submission appears in the student workspace. |
| T07 | Log in as `professional@workbench.demo` / `workbench123` | Professional console shows only its own challenges and their submissions; no student portfolio controls. |
| T08 | Open a submission from professional console, score it, add feedback and choose a decision | Review is saved and status/score/feedback appear in student workspace. |
| T09 | Open `/portfolio` while signed in as professional | Access is denied (HTTP 403). |
| T10 | Log in as `admin@workbench.demo` / `workbench123` | Admin overview shows platform-level demo totals and all submissions. |
| T11 | Open `/docs` | Documentation and demo/AI disclosures load. |
| T12 | Sign out | User session is cleared and public Explore page is shown. |

## Synthetic data and safe testing

The seeded accounts and challenges are fictional. Use dummy project links and dummy explanations only. Cybersecurity activities are limited to intentionally vulnerable training environments or systems for which explicit authorisation exists. Do not test public websites without permission.
