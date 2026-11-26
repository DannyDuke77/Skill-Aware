# Skill-Aware

Skill-Aware is a Django application for student and project groups. It combines user profiles and skills with public or private groups, tasks, deliverables, submissions, discussions, and downloadable group reports.

## Overview

Users can create an account, maintain skills and profile information, join or create groups, and work on assigned tasks. Group creators become group leaders and can manage tasks and submissions. Task assignment uses member skills to recommend suitable group members.

The project contains four Django apps:

- `core` — home page and FAQ.
- `accounts` — authentication, profiles, and skills.
- `groups` — public/private groups, memberships, discussions, and PDF reports.
- `tasks` — task assignment, comments, deliverables, and submissions.

## Key features

- **Accounts and profiles:** Registration and login, profile details, active-account checks, and a predefined catalog of technical, creative, business, and academic skills.
- **Public and private groups:** Group creation and joining, membership roles, private invite links, member search/removal, and group leader controls.
- **Discussion boards:** Group threads and replies for group members.
- **Skill-aware tasks:** Skill-based member recommendations, task assignment, deadlines, comments, and progress tracking.
- **Submissions:** One submission per assigned user and task, with a file or note, a 5 MB file limit, and pending/approved/rejected status.
- **Deliverables:** Task deliverables with assignees and deadlines, plus personal pending/completed lists.
- **Reports:** PDF reports for group creators with member and task information.
- **Django admin:** Registered models for profiles, skills, groups, memberships, tasks, submissions, comments, and deliverables.

## User roles

- **Student:** Default profile role; participates in groups and tasks.
- **Group Leader:** Creates and manages a group, assigns tasks, and reviews submissions.
- **Lecturer:** Defined profile role; no additional role-specific permissions are implemented.
- **Admin:** Defined profile role; Django superusers access the Django admin panel.

The `group_leader` membership role is distinct from the profile `role` field. Several permissions are checked directly in views, including report access, submission status changes, and private-link regeneration. The repository does not implement a comprehensive global role-and-permission system.

## Technology stack

- Python
- Django 5.2.5
- SQLite
- Django templates
- HTML, Tailwind CSS (CDN), and Alpine.js (CDN)
- ReportLab for PDF generation
- Django authentication and `FileField` uploads

No Python dependency manifest or pinned dependency list is included. Django and ReportLab must be installed manually. Tailwind CSS and Alpine.js are loaded from CDNs rather than bundled locally.

## Project structure

```text
Skill-Aware/
├── .gitignore
└── SkillAware/
    ├── manage.py
    ├── db.sqlite3
    ├── SkillAware/          # Project settings and root URLs
    ├── core/                # Home page and FAQ
    ├── accounts/            # Users, profiles, skills, and authentication
    ├── groups/              # Groups, memberships, discussions, and reports
    └── tasks/               # Tasks, submissions, comments, and deliverables
```

## Installation and setup

### Prerequisites

- Python 3
- `pip`
- Django
- ReportLab

A Python version is not pinned in the repository.

### Clone the repository

```bash
git clone https://github.com/DannyDuke77/Skill-Aware.git
cd Skill-Aware
```

### Create a virtual environment

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
python -m pip install django reportlab
```

Because the repository has no dependency manifest or lock file, exact package versions are not specified.

### Run migrations and start the application

```bash
cd SkillAware
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The Django admin is available at `/admin/`.

## Environment configuration

The project does not read environment variables. Settings are written directly in `SkillAware/SkillAware/settings.py`:

- Debug mode is enabled.
- `ALLOWED_HOSTS` is empty.
- SQLite is used at `BASE_DIR / 'db.sqlite3'`.
- The configured time zone is `Africa/Nairobi`.
- Login, login redirect, and logout redirect routes are configured.

A Django development secret key is present in the source. Do not reuse it outside local development, and no production environment configuration is provided.

## Usage

Register or log in, add skills to your profile, and create or join a group. Group leaders can create and assign tasks, while assigned members can submit work and manage deliverables. Submissions are reviewed by the group creator, and eligible group creators can generate PDF reports.

## Known limitations

- The repository has no dependency manifest or pinned dependency list.
- It uses development settings, including `DEBUG = True`, an empty `ALLOWED_HOSTS`, and a checked-in development secret key.
- SQLite and the checked-in `db.sqlite3` are used directly.
- The test modules contain no substantive test cases.

## License

No licence file or licence metadata is present in the repository, so no licence is asserted.
