# OFSD – Online Faculty Staff Directory for Multi University

Software Engineering project, Phase 2. Flask (MVC) + SQLite + Bootstrap 5.

## Run
```bash
pip install -r requirements.txt
flask --app app init-db        # creates ofsd.sqlite3 with fictional demo data
flask --app app run            # http://127.0.0.1:5000
```
Admin area: `/admin/login` – demo account `admin / admin123` (change it; set `OFSD_SECRET`).

## Test
```bash
python -m pytest               # 51 test cases (TC01-TC51)
```

## Structure (MVC)
| Layer | Folder |
|---|---|
| Model | `models/` |
| View | `templates/`, `static/` |
| Controller | `controllers/` |

Docs: `docs/OFSD_SRS_Phase2.docx`, diagrams in `docs/diagrams`, Jira backlog `docs/jira_import.csv`, poster `docs/OFSD_Poster_A2.pdf`.

## Modules
Authentication · Public list/profile · Search · Faculty management · University management · Department management.
