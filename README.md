# Campus Desk

A lost-and-found practice board built with Python, Streamlit and SQLite. Post a fictional report, filter by item name, type and status, mark it returned, reopen it or delete a resolved report with confirmation.

## Run on Windows

Open this folder in VS Code. Run these commands separately in PowerShell. The first two are initial setup with Python 3.12.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
~~~

Use the local address the terminal prints. Stop with Ctrl+C. For an optional single-user database that survives restarts, stop the demo and run this command in the same folder.

~~~powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost -- --save
~~~

This creates campus.db beside board.py. Keep that file off GitHub. Demo records do not transfer into the file.

## Try it

Post a Lost report for Blue bottle at Library. Add a Found report for Blue bottle at Lab. Search BOTT, filter Found and mark the result returned. Switch to Resolved to reopen or delete it. Clear the search and select All and Open to return to the original view.

## How it works

app.py handles the interface. board.py creates the reports table and executes parameterized SQL. The default mode holds one in-memory database per Streamlit session. Each fresh session starts empty. The local save mode uses a file on this machine.

## Demo hosting

Deploy app.py, board.py and requirements.txt together at the repository root on Streamlit Community Cloud. Use Python 3.12 and the app.py entry point. Leave the save flag off. There is no shared online board, identity verification, claim approval or moderation. Use invented data only, with no contact details, real IDs or names.

This learning project was prepared with AI assistance. Check event rules before reusing any code.
