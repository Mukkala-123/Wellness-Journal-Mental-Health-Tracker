# Find application to run link
_Exported on 9/18/2025 at 12:47:55 GMT+5:30 from Cursor (1.6.27)_

---

**User**

give me application to run link 

---

**Cursor**

I'll quickly check `app.py` to confirm which host/port the app runs on so I can give you the exact link.

I checked `app.py` and it runs with the default Flask settings (127.0.0.1:5000).

- **Local link**: `http://localhost:5000/` (or `http://127.0.0.1:5000/`)

If it’s not running yet, start it from `C:\wellness_journal`:
```powershell
python app.py
```

- You can access key pages:
  - **Home**: `http://localhost:5000/`
  - **Register**: `http://localhost:5000/register`
  - **Login**: `http://localhost:5000/login`

I confirmed the app uses the default host and port, so the local URL above will work.

```powershell
python app.py
```

---

**User**

you once run and give me link to run

---

**Cursor**

I'll install dependencies, then start the Flask app in the background so you can open it locally.

- **Your app is running locally. Open**: `http://localhost:5000/`
- If that doesn’t load, try: `http://127.0.0.1:5000/`

Status: I installed dependencies and started `python app.py` in the background. You can stop it later by closing the terminal session or killing the process.

