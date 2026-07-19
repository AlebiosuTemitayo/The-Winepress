# Threshing Floor

Media department task/event/inventory hub for WinePress Church. Built with Django + HTMX.

This is **Stage 1 — Foundation**. See `PROGRESS.md` for what's built and what's next.

## Setup (on your laptop)

1. **Unzip this project** and open a terminal inside the folder.

2. **Create a virtual environment** (keeps this project's packages separate from everything else on your machine):
   ```
   python3 -m venv venv
   ```
   Activate it:
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Set up the database** (creates `db.sqlite3` with all tables):
   ```
   python manage.py migrate
   ```

5. **Create your own admin account** (replaces the dev one baked into this zip):
   ```
   python manage.py createsuperuser
   ```
   Follow the prompts. After it's created, open a Django shell to set its role/status:
   ```
   python manage.py shell
   ```
   Then paste:
   ```python
   from accounts.models import User
   u = User.objects.get(email="your-email-here")
   u.role = User.Role.ADMIN
   u.status = User.Status.APPROVED
   u.save()
   exit()
   ```

6. **Run the dev server:**
   ```
   python manage.py runserver
   ```
   Visit `http://127.0.0.1:8000/` — you'll land on the login page. Log in with the admin account you just created.

   Try registering a second (non-admin) account in a private/incognito tab — it'll sit as "Pending" until you approve it at `http://127.0.0.1:8000/admin/accounts/user/`.

## Pushing to your own GitHub repo

1. On GitHub.com, create a new **private** repository (don't initialize it with a README — this folder already has one).
2. Back in your terminal, inside this project folder:
   ```
   git init
   git add .
   git commit -m "Stage 1: Foundation — auth, roles, pending approval, base theme"
   git branch -M main
   git remote add origin <your-repo-url-from-github>
   git push -u origin main
   ```

That's it — `db.sqlite3` and `venv/` are already excluded via `.gitignore`, so only your code gets pushed.
