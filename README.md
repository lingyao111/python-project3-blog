# Yao’s notebook · Python Project 3

A personal blog built with Django. Anyone can read all posts. Signed-in authors can publish and edit their own posts. The homepage shows the newest posts first. Version **1.0.0** is recorded in `VERSION`.

## Local setup

Tested with Python 3.12, Django 5.2 and SQLite. No external database, JavaScript build or API key is needed. Run the commands from the directory containing `manage.py`.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py setup_demo
.\.venv\Scripts\python.exe manage.py runserver
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py setup_demo
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Leave the terminal running. Stop with Ctrl+C. For later commands below, use the virtual environment's Python (on Windows, replace `python` with `.\.venv\Scripts\python.exe`).

## Prepare the data

1. The local command `setup_demo` creates **yao** (superuser), **mina** and **kai** (ordinary users). Copy their randomly generated passwords from the terminal. Repeating the command leaves existing accounts unchanged. Use `python manage.py changepassword mina` to reset a local password, replacing the username as needed.
2. As **yao**, visit <http://127.0.0.1:8000/admin/>. Choose **Blogs → Blog posts → Add blog post** twice. Copy the title and body of each entry in `examples.json`. Use separate paragraphs in place of the escaped newlines. Owner and creation time are assigned automatically. Sign out of admin.
3. For a quick replay on a fresh database, `python manage.py setup_demo --with-posts` imports the same texts when the table is empty. Skip manual entry in that case. The report uses the manual admin route.
4. To choose different usernames, omit the demo command, run `python manage.py createsuperuser` and create two ordinary users under **Authentication and Authorization → Users** in admin. Leave staff and superuser boxes off.

## Verify the workflow

| Session | Action | Expected result |
| --- | --- | --- |
| Guest | Open the homepage and follow either title | Both posts are dated. Full text is public. |
| Guest | Open `/posts/new/` or an existing edit URL | Login opens with a return URL. |
| mina | Choose **New post**, fill both fields and publish | Count rises from two to three. Note the post ID. |
| mina | Copy the **Edit post** URL, edit the title, save, reload | ID, author, creation time and count stay unchanged. The new title remains. |
| kai | In a separate browser session, read Mina’s post and paste the copied edit URL | Reading works. Editing returns HTTP 403. |
| Guest | Reload the homepage | The saved title remains. |

Run `python manage.py check` and `python manage.py test blogs -v 2`. The tests use an isolated database. They exercise both GET and POST, including a direct edit request from the wrong account.

## Code map

- `Blog/settings.py` and `Blog/urls.py` configure the project, authentication, admin and SQLite.
- `blogs/models.py` and `blogs/migrations/` define and create the BlogPost table.
- `blogs/views.py` checks ownership before binding any edit form. `blogs/forms.py` exposes only title and text.
- `blogs/templates/` contains separate new and edit pages. `blogs/static/blogs/` holds the local layout and graph illustration.

This configuration is for local coursework only. Keep the development server on loopback. The generated key, database and virtual environment are excluded from source control. Pages and screenshots use sample articles written for this project. The diagram is a local SVG showing the graph in the BFS example.
