# Skill-Aware

Skill-Aware is a Django-based group and task management application for students and project teams. It combines user profiles and predefined skills with public or private groups, role-based group memberships, task assignment, deliverables, submissions, discussion threads, and PDF group reports.

The repository uses Django's built-in authentication and SQLite database, server-rendered HTML templates, Tailwind CSS and Alpine.js loaded through CDNs, and ReportLab for PDF generation.

## Overview

Users can create an account, maintain a profile and selected skills, create or join groups, and take part in group tasks. Group creators become group leaders and can manage tasks and submissions. Assignment uses the skills declared on both the task and member profiles to recommend suitable members.

The application is organized into four Django apps:

- `core` — landing page and FAQ.
- `accounts` — authentication, profiles, and skills.
- `groups` — public/private groups, memberships, discussion boards, invitations, and reports.
- `tasks` — task assignment, comments, deliverables, and submissions.

## Key features

### Accounts and profiles

- Django user registration and login/logout.
- Registration collects username, name, email, bio, course, and year of study.
- A `Userprofile` is created for each registered user.
- Profiles expose a role (`student`, `group_leader`, `lecturer`, or `admin`) and an account-active flag.
- Users can select and remove from a predefined set of technical, creative, business, and academic skills.
- Inactive profiles are prevented from logging in by the custom login form.
- Django's password validators are enabled for account creation.

### Groups

- Public and private groups.
- Group creation by authenticated users; the creator automatically receives the `group_leader` membership role.
- Public groups appear in the Explore view.
- Private groups receive a generated invite link and are intended to be found using that link.
- Search for public and accessible group names or descriptions.
- Join or leave groups; group leaders cannot leave their own group.
- Group leaders can remove ordinary members and regenerate private-group links.
- Group details list members and expose task, discussion, and management workflows.
- Group leaders can download a PDF report containing members, tasks, completion counts, assignments, and deliverables.

### Discussions

- Members can create discussion threads inside a group.
- Thread pages support replies.
- Thread and reply access is controlled in the views used for board membership checks.

### Tasks and submissions

- Group leaders can create and edit tasks.
- Tasks contain a title, description, deadline, completion state, required skills, and assignments.
- Tasks recommend group members whose profiles contain at least one required skill.
- If a task has no required skills, all group members are returned as recommendations.
- Assignment is limited to the group memberships returned as recommendations.
- Assigned users have a personal task list.
- Assigned users can submit a file, a note, or both.
- Submission files are limited to 5 MB by the submission form.
- Each user is allowed one submission record per task.
- Group leaders can approve or reject submissions.
- Task comments are available on task detail pages.

### Deliverables

- Task detail pages allow deliverables to be created and assigned to task assignees.
- Deliverables have a title, optional description, assignee, deadline, and completion state.
- Assigned users can mark deliverables done once.
- A “My Deliverables” view separates pending and completed deliverables.
- The base template displays a pending-deliverable count for authenticated users.

## User roles

The code defines both profile roles and group membership roles:

- **Student** — default `Userprofile.role`; participates in groups and tasks.
- **Group Leader** — profile role choice and the `group_leader` role in `GroupMembership`; creates/owns groups and can manage group tasks and submissions.
- **Lecturer** — defined profile role choice, with no additional separate permissions implemented in the views.
- **Admin** — defined profile role choice; Django administrators use `is_superuser`/Django admin permissions for the admin panel.

Several permissions are also implemented directly in views rather than through Django permission classes. In particular:

- Task submission status changes require the submitting task's group creator to be the current profile.
- PDF report generation requires the current profile to be the group creator.
- Private invite-link regeneration requires the current profile to have `group_leader` membership.
- Discussion posting is intended for group members.

The repository does not define a comprehensive global role-and-permission policy beyond these checks.

## Technology stack

- **Language:** Python
- **Framework:** Django 5.2.5 (as indicated by project settings/comments)
- **Database:** SQLite (`db.sqlite3`)
- **Templates:** Django Template Language
- **Frontend:** HTML, Tailwind CSS browser build loaded from a CDN, and Alpine.js loaded from a CDN
- **PDF generation:** ReportLab
- **Authentication:** Django built-in `User` model and authentication system
- **File uploads:** Django `FileField` stored under `task_submissions/`

No Python dependency manifest is present in the repository. The imports that must be available include Django and ReportLab. Tailwind CSS and Alpine.js are loaded from CDNs by the templates rather than installed as local dependencies.

## Project structure

```text
Skill-Aware/
├── .gitignore
└── SkillAware/
    ├── manage.py
    ├── db.sqlite3
    ├── SkillAware/
    │   ├── settings.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    ├── core/
    │   ├── views.py
    │   ├── urls.py
    │   └── templates/core/
    ├── accounts/
    │   ├── models.py
    │   ├── forms.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── migrations/
    │   └── templates/accounts/
    ├── groups/
    │   ├── models.py
    │   ├── forms.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── migrations/
    │   └── templates/groups/
    └── tasks/
        ├── models.py
        ├── forms.py
        ├── views.py
        ├── urls.py
        ├── migrations/
        └── templates/tasks/
```

## Installation and setup

### Prerequisites

- Python 3
- `pip`
- Django
- ReportLab

A Python version is not formally pinned in the repository.

### 1. Clone the repository

```bash
git clone https://github.com/DannyDuke77/Skill-Aware.git
cd Skill-Aware
```

### 2. Create and activate a virtual environment

On Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/bin/activate
```

On Windows (Command Prompt):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

The repository does not contain `requirements.txt`, `pyproject.toml`, or another dependency manifest. Install the packages imported by the project directly:

```bash
python -m pip install django reportlab
```

Pinning exact versions is left to the developer because the repository does not provide a lock file.

### 4. Enter the Django project directory

```bash
cd SkillAware
```

All remaining commands assume this directory, where `manage.py` is located.

### 5. Apply migrations

```bash
python manage.py migrate
```

The settings use `SkillAware/db.sqlite3`, and the repository also includes an existing SQLite database. Running migrations updates that database.

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

The Django admin panel is available at `/admin/` after starting the server. Superuser accounts can manage registered Django models, including profiles, skills, groups, memberships, tasks, submissions, comments, and deliverables.

### 7. Start the development server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Environment configuration

The project does not currently read environment variables. Settings are written directly in `SkillAware/SkillAware/settings.py`:

- `DEBUG = True`
- `ALLOWED_HOSTS = []`
- SQLite database at `BASE_DIR / 'db.sqlite3'`
- Time zone: `Africa/Nairobi`
- Login URL: `/accounts/login/`
- Login redirect: `/`
- Logout redirect: `/`
- Default language: `en-us`

The repository contains a Django development `SECRET_KEY` and `DEBUG = True`. They are not suitable for a deployed environment. No environment-variable loader or production configuration is provided.

No external API keys or additional environment variables are referenced by the code.

## Usage

1. Register at `/accounts/signup/`.
2. Add skills at `/accounts/add-user-skill/` after registration.
3. Open profile management at `/accounts/profile/` to review created and joined groups and modify skills.
4. Browse public groups at `/groups/` or search at `/groups/search-groups/`.
5. Create a group at `/groups/create-group/` if authenticated. The creator becomes the group leader.
6. Open a group detail page to create tasks, review members, open the discussion board, or generate a report.
7. Create a task and then assign it to recommended skill-matching members.
8. Open **My Tasks** or **Deliverables** to work on assignments.
9. Assigned users submit files or notes; group leaders approve or reject submissions.

## Known limitations

- There is no dependency manifest or pinned dependency list.
- The project is configured for Django development use only, with `DEBUG = True`, an empty `ALLOWED_HOSTS`, and a checked-in development secret key.
- SQLite and the checked-in `db.sqlite3` are used directly.
- No media settings or production file-storage configuration are defined; uploaded submission files use Django defaults.
- Some templates depend on internet access for Tailwind CSS and Alpine.js CDNs.
- The repository's test modules contain no substantive test cases.
- Role choices exist for lecturer and admin profiles, but most authorization is implemented as direct view checks rather than a complete role-and-permission system.
- A few view-level permission assumptions may allow or deny access differently depending on membership and group ownership; authorization should be audited before deployment.

## License

No licence file or licence metadata is present in the repository, so no licence is asserted.
