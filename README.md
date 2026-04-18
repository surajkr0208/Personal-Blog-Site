# 📝 Personal Blog Site

A professional, full-featured personal blog built with Python Flask, featuring a stunning dark glassmorphism UI, rich text editing, user authentication, and an admin dashboard.

---

## 🚀 Quick Start

### 1. Create a virtual environment (recommended)
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the development server
```bash
python app.py
```

### 4. Open in browser
Navigate to: **http://127.0.0.1:5000**

The database (`blog.db`) and default categories are created automatically on first run.

---

## 🗂️ Project Structure

```
Personal Blog Site/
├── app.py              # Flask application, routes & logic
├── models.py           # SQLAlchemy database models
├── requirements.txt    # Python dependencies
├── static/
│   ├── css/style.css   # Dark glassmorphism design system
│   └── js/main.js      # Animations & interactions
└── templates/          # Jinja2 HTML templates
    ├── base.html
    ├── index.html
    ├── post.html
    ├── create_post.html
    ├── edit_post.html
    ├── login.html
    ├── register.html
    ├── profile.html
    ├── category.html
    ├── search.html
    └── dashboard.html
```

---

## ✨ Features

- **Rich Text Editor** — Quill.js WYSIWYG for writing beautiful posts
- **Authentication** — Secure register/login with hashed passwords
- **Post Management** — Create, edit, delete, draft/publish toggle
- **Categories** — Filter posts by Technology, Life, Travel, Food, Design, Coding
- **Comments** — Readers can leave comments on posts
- **Search** — Full-text search across titles and content
- **Admin Dashboard** — Overview stats and post management table
- **Author Profile** — Bio, avatar, post history
- **Modern Dark UI** — Glassmorphism cards, electric cyan accents, smooth animations
- **Responsive** — Mobile-first, works on all screen sizes

---

## 🔐 First User

Register an account at `/register`. The first user is automatically granted admin privileges (or any user can access the dashboard for their own posts).

---

## 🎨 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3 + Flask |
| Database | SQLite + SQLAlchemy ORM |
| Auth | Flask-Login + Werkzeug |
| Editor | Quill.js |
| Templating | Jinja2 |
| Styling | Vanilla CSS (Dark Glassmorphism) |
| Fonts | Google Fonts — Inter + Playfair Display |
