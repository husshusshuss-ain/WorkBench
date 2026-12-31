# WorkBench

### From Skills to Real-World Experience.

**WorkBench is a skill-based practical challenge platform that helps students turn what they know into what they can actually do.**

Students learn programming languages, design tools, frameworks, and other technical skills, but knowing a skill does not necessarily mean knowing how to apply it. WorkBench bridges this gap by connecting students with practical challenges created by professionals, giving them opportunities to apply their existing knowledge, develop additional skills, and receive constructive feedback.

<p align="center">
  <strong>Your Skills Have Potential. WorkBench is the Place to Prove It.</strong>
</p>

---

## Table of Contents

- [The Problem](#-the-problem)
- [Our Solution](#-our-solution)
- [How WorkBench Works](#-how-workbench-works)
- [Key Features](#-key-features)
- [User Roles and Access](#-user-roles-and-access)
- [Initial Focus and Future Scalability](#-initial-focus-and-future-scalability)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Demo Accounts](#-demo-accounts)
- [Documentation](#-documentation)
- [Security and Limitations](#-security-and-limitations)
- [Future Improvements](#-future-improvements)
- [SDG Alignment](#-sdg-alignment)
- [AI and Tools Disclosure](#-ai-and-tools-disclosure)
- [Team](#-team)

---

## 🔴 The Problem

Students spend years acquiring academic and technical knowledge, yet many struggle to translate what they learn into practical problem-solving abilities.

A student who knows Python may not know what real-world problems they can solve with it. Someone familiar with Figma may not know what practical design tasks they are capable of completing.

The problem is not necessarily a lack of skills. It is often a lack of opportunities to discover, apply, and demonstrate those skills.

This creates three major gaps:

**1. The Application Gap**

Students learn individual skills but struggle to understand how those skills translate into practical tasks and meaningful solutions.

**2. The Opportunity Gap**

Students often lack a structured way to discover small, achievable challenges that match the skills they already possess. They may not know where to start or what they can accomplish with their current knowledge.

**3. The Feedback Gap**

Students have limited opportunities to receive meaningful feedback on their practical work, understand where they need improvement, and demonstrate their abilities to others.

As a result, students may complete courses and accumulate technical knowledge without having enough evidence of how effectively they can apply it.

**The central question is: How can students move beyond simply learning skills and get opportunities to prove what they can do with them?**

## 💡 Our Solution

WorkBench bridges the gap between learning and practical application through a challenge-based platform.

Professionals create focused, real-world-inspired challenges. Students discover these challenges based on their existing skills or preferred academic domains.

Instead of requiring students to know an entire profession or career path, WorkBench helps them identify manageable tasks they can approach with the skills they already have.

Each challenge provides:

- A clearly defined practical problem.
- Two or three relevant skills required to approach the task.
- Expected deliverables.
- Evaluation criteria.
- Additional skills or learning resources where applicable.

Students complete the challenges and submit their work with an explanation, project link, or other relevant evidence.

Professionals can then review submissions, provide constructive feedback, and assess the students' work.

WorkBench follows a simple process:

**Existing Skills → Relevant Challenges → Practical Application → Professional Feedback → Demonstrable Work**

The goal is not to replace traditional education or courses. It is to give students a practical environment where they can discover the value of their knowledge, identify what they need to improve, and demonstrate what they are capable of doing.

---

## ⚙️ How WorkBench Works

### For Students

1. Sign in to the student experience.
2. Explore challenges by domain or search using skills they already know.
3. Open a challenge to understand its problem, required skills, and deliverables.
4. Identify any additional skills they need to develop.
5. Complete the task and submit their work.
6. Receive feedback from professionals and improve their practical abilities.

### For Professionals

1. Access the professional experience.
2. Create a practical challenge with a description, required skills, and deliverables.
3. Monitor how many students respond to their challenges.
4. Review submitted work.
5. Provide constructive feedback and evaluate submissions.

---

## ✨ Key Features

### 1. Skill-Based Challenge Discovery

Students can explore opportunities based on skills they already know, rather than having to choose a career path first.

For example:
- A student who knows Python can explore relevant programming or data-related tasks.
- A student familiar with Figma can discover interface and design challenges.
- A student interested in cybersecurity can explore suitable security-learning challenges.

### 2. Domain-Based Exploration

Students can explore challenges across different CSE domains, helping them discover practical applications of their knowledge.

### 3. Structured Challenges

Each challenge is designed to communicate what needs to be solved, which skills are relevant, and what students are expected to submit.

### 4. Practical Work Submission

Students can submit their work along with explanations or project links, allowing their practical efforts to be reviewed.

### 5. Professional Challenge Creation

Professionals can create challenges and provide students with practical problems to work on.

### 6. Submission Review and Feedback

Professionals can review student submissions and provide feedback to support improvement.

### 7. Student Progress and Portfolio

WorkBench aims to help students build a record of their practical work and learning progress.

---

## 👥 User Roles and Access

WorkBench separates its experiences according to user roles.

| Role | Responsibilities |
|---|---|
| Student | Discover challenges and submit practical work. |
| Professional | Create challenges, monitor responses, and review submissions. |
| Administrator | Manage and oversee the platform. |

### Current MVP Access

The current prototype provides separate role-based experiences.

- Student access is available through the student demo account.
- Professional access is restricted to a designated demo account.
- Administrator access is restricted to a designated demo account.

Professional and administrator access is not currently open to unrestricted public registration. This is a controlled-access approach for the MVP demonstration.

### Future Access Model

Future development will include a formal professional onboarding process, appropriate identity or organisation verification, and expanded administrative management.

---

## 🌍 Initial Focus and Future Scalability

WorkBench is initially developed for **Computer Science and Engineering (CSE) students**.

This is the first implementation phase, not a permanent limitation of the platform.

Starting with CSE allows us to establish and test the challenge-based learning model within a clearly defined academic community before expanding into other disciplines.

### Our Long-Term Vision

We aim to expand WorkBench to students from different academic backgrounds, making it a broader skill-to-practice platform.

Potential future domains include:

- Business and Management
- Engineering
- Design and Creative Arts
- Economics
- Social Sciences
- Other academic disciplines

For example:

| Student's Background | Possible Challenge |
|---|---|
| CSE | Build a small application or analyse a dataset. |
| Business | Develop a market research report. |
| Design | Create a user interface for a given problem. |
| Economics | Analyse a dataset and explain its implications. |
| Engineering | Develop or evaluate a practical engineering solution. |

The underlying idea remains the same: help students discover what they can do with the skills they already possess and give them opportunities to develop further.

**We are starting with CSE, but our vision is to make practical skill application accessible to students across disciplines.**

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework and application routing |
| SQLite | Database |
| HTML | Web page structure |
| CSS | Interface styling |
| JavaScript | Client-side interactions |
| Git and GitHub | Version control and collaboration |
| Render | Web application deployment |

---

## 📁 Project Structure

```text
WorkBench/
│
├── app.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html
│   ├── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── ...
│
├── design/
│
└── instance/
    └── workbench.db
```

The database file is generated or maintained locally and is excluded from version control.

*Note: The exact contents of the templates and static directories may vary as the project develops.*

---

## 🚀 Getting Started

Follow these instructions to run WorkBench locally.

### Prerequisites

- Python installed on your computer.
- Git installed.
- A code editor such as Visual Studio Code.

### 1. Clone the Repository

```bash
git clone https://github.com/husshusshuss-ain/WorkBench.git
```

### 2. Navigate to the Project Directory

```bash
cd WorkBench
```

### 3. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the Application

Set a secure secret key through an environment variable before running the application.

For PowerShell:

```powershell
$env:SECRET_KEY = "replace-with-a-random-secret"
```

Never commit real secret keys or credentials to GitHub.

### 6. Run WorkBench

```bash
python app.py
```

### 7. Open in Your Browser

```text
http://127.0.0.1:5000
```

---

## 🔑 Demo Accounts

The following accounts are intended for the prototype demonstration.

| Role | Email | Password |
|---|---|---|
| Student | student@workbench.demo | workbench123 |
| Professional | professional@workbench.demo | workbench123 |
| Admin | admin@workbench.demo | workbench123 |

**Important:** These are demonstration credentials, not personal accounts. Availability depends on the database being initialized with the demo data.

---

## 📖 Documentation

Detailed project documentation is available at:

```text
/docs
```

The documentation page provides additional information about the platform and its functionality.

**Live Application:** https://workbench-qlpo.onrender.com

**GitHub Repository:**  
https://github.com/husshusshuss-ain/WorkBench

---

## 🔐 Security and Limitations

WorkBench is an MVP developed for a hackathon demonstration. It should not be treated as a production-ready platform.

Current considerations include:

- Professional and administrator access is restricted to designated demo accounts.
- The current implementation focuses on CSE students.
- Demo data is synthetic and should not be interpreted as real user activity.
- Professional identity verification is a future improvement, not a completed feature.
- Persistent production database infrastructure and additional deployment hardening would be needed for a larger user base.
- Cybersecurity-related challenges should use deliberately vulnerable training environments or authorised labs, never systems without permission.

---

## 🚧 Future Improvements

Our planned development directions include:

1. **Cross-Disciplinary Expansion:** Extend the platform beyond CSE to support students from different academic backgrounds.
2. **Professional Onboarding:** Introduce professional registration and an appropriate verification process.
3. **Expanded Administrative Tools:** Improve platform administration and moderation.
4. **Enhanced Skill Matching:** Improve recommendations based on existing skills, missing skills, and challenge requirements.
5. **Community Interaction:** Expand opportunities for students to discuss work and exchange feedback.
6. **Portfolio Development:** Improve how students showcase completed challenges and professional evaluations.
7. **Scalable Infrastructure:** Introduce more robust database and deployment infrastructure for broader adoption.

---

## 🌱 SDG Alignment

### United Nations Sustainable Development Goal 8: Decent Work and Economic Growth

WorkBench aligns with SDG 8 by supporting skill development, practical competence, and employment readiness.

By helping students apply their knowledge to practical challenges, receive feedback, and build demonstrable experience, WorkBench aims to contribute to a more capable and prepared future workforce.

---

## 🤖 AI and Tools Disclosure

Generative AI tools, including ChatGPT, were used during the development of WorkBench for:

- Development planning and feature structuring.
- Code generation and refinement.
- Debugging guidance.
- UI/UX design discussions.
- Documentation and submission preparation.

Figma was used for interface design and planning.

The development team is responsible for reviewing, understanding, testing, and maintaining the submitted project. All AI-assisted contributions are disclosed as part of the project documentation.

Third-party dependencies are listed in `requirements.txt`.

---

## 👩‍💻 Team - CORE3

**Project:** WorkBench  
**Hackathon:** SEU CS Spark'26

**Team Members:**

-Farhana Hussain
- Afia Islam
- Suriya Jahan Moumi

---

<p align="center">
  <strong>WorkBench — Learn by doing. Prove what you can do.</strong>
</p>
