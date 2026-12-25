# Campus Desk

A student lost-and-found demo built with **Python**, **Streamlit** and **SQL**. Search for a lost item by name, narrow the results to found items and follow a report from open to returned.

<!-- Replace this comment with a live demo link after deployment. -->
<!-- Add your own screenshot here if available. -->

## Try a report

If a report for a blue bottle is available, enter `bott` in the search field and press Enter. Select **Found** to narrow the list, then switch between **Open** and **Resolved**. Select **Refresh reports** to fetch updates made by another visitor.

Each report has its own ID. Two bottles with the same description can be tracked separately. Search suggests possible matches. A person must verify ownership before any real return.

## Storage and access

| Mode | Where reports live | Who can edit |
| --- | --- | --- |
| Practice | In memory until the browser session ends | The current visitor in that session |
| Local save | A SQLite file on the laptop | The local operator |
| Shared | A PostgreSQL database | A demo editor with the separate editor key |

Anyone who can access the shared app can read its reports. Use imaginary examples. This is a learning prototype with a shared editor key. A real campus rollout would need individual accounts, permissions, moderation and claim verification.

## Run on Windows

Use Python 3.12. Open the repository folder in VS Code, then enter each line in PowerShell.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
~~~

Use the local URL printed by Streamlit. Stop with Ctrl+C. To use a local database, run the next command. The save flag explicitly selects SQLite even if cloud credentials are configured.

~~~powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost -- --save
~~~

## How it works

- `app.py` renders the page, selects a storage mode and checks editor access on the server.
- `board.py` provides the original SQLite operations.
- `cloud_board.py` runs parameterized PostgreSQL queries through Psycopg. Each action closes its connection on completion.
- `setup.sql` defines the reports table and the permissions for the application role.
- `requirements.txt` lists the versions to install.

## Host the shared demo

1. Deploy this repository on Streamlit Community Cloud using `app.py` and Python 3.12.
2. Create a new, empty Neon project. Run `setup.sql` as the project owner in the SQL Editor. This creates `public.campus_reports` and a restricted role called `campus_app`.
3. In the same branch, reset the initial password for **campus_app** once under **Roles**. Choose **Connect**, select that role and copy its pooled connection URI.
4. Generate a separate editor key with at least 24 random characters. Store the real values in the app's Streamlit Secrets settings. Keep credentials outside the repository.

~~~toml
[campus]
database_url = "<pooled PostgreSQL URI for campus_app>"
editor_key = "<private random editor key>"
~~~

5. Open the hosted app and confirm the **Shared board** banner. Use **Editor access** to post a fictional report. Check the same link from another browser, then lock editing.

Local practice rows are separate. The shared board starts empty. SQL in the repository has to be run by the project owner during setup. Pushing the file to GitHub alone does not create a table.

This project was developed as a learning exercise with AI assistance.
