# Nocturne Game Companion

Nocturne Game Companion is a Flask web application for browsing a sample video-game catalog, filtering and ranking games, recording gaming sessions, and requesting AI-assisted recommendations. It demonstrates imperative, object-oriented, functional, and declarative programming, and includes two Racket domain-specific languages (DSLs).

The AI assistant uses the catalog and up to ten recent saved gaming sessions (game titles and session lengths) as context. Session notes are not sent to the AI service.

This guide covers **GitHub Codespaces** and running from a **Terminal** on macOS, Linux, or Windows. Follow the section for your setup.

## What you need

- Python 3.10 or newer
- An internet connection for installing Python packages and making live AI requests
- An OpenAI API key only if you want to use live AI recommendations
- Racket only if you want to run the DSLs and their tests directly (the app has Python fallback checks if Racket is not installed)

## Run in GitHub Codespaces

1. On the repository page, select **Code** > **Codespaces** > **Create codespace on main**.
2. In the Codespaces terminal, confirm Python is available:

   ```bash
   python3 --version
   ```

3. Create and activate a virtual environment, then install the dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

4. Start the app so Codespaces can forward its port:

   ```bash
   FLASK_HOST=0.0.0.0 python app.py
   ```

5. When Codespaces prompts to open forwarded port **5000**, select **Open in Browser**. If no prompt appears, open the **Ports** tab and use the link for port 5000. Keep the terminal process running while using the app; press **Control+C** to stop it.

The database is initialized automatically on first run. You can use all non-AI features without an API key.

### Optional: enable AI recommendations in Codespaces

Do not put an API key in the README, source code, or a terminal command. In the repository's **Settings** > **Secrets and variables** > **Codespaces**, create a secret named `OPENAI_API_KEY` with your own valid key. Create or restart the Codespace after adding the secret, then start the app as above. The app reads the secret from its environment.

## Run from a Terminal (Linux or macOS)

Clone the repository and move into its directory:

```bash
git clone https://github.com/DragonsOfTarkir/Nocturne-Games.git
cd Nocturne-Games
```

Create a virtual environment, install dependencies, and start the app:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). To stop the app, press **Control+C** in the terminal. For Windows PowerShell instructions, see the Windows section below.

To optionally use AI recommendations from a terminal without putting the key in shell history, start the app with:

```bash
printf "OpenAI API key: "
read -s OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
python app.py
```

The key is only set for that terminal session. Stop the app with **Control+C** when finished.

## 1. Download and extract the project

1. Download the project ZIP from the course submission package.
2. Extract the ZIP to a folder you can find easily, such as `Documents`.
3. Open the extracted `Nocturne_Game_Companion` folder. It should contain `app.py`, `requirements.txt`, `README.md`, `DSL_1.rkt`, `DSL_2.rkt`, `prototypes`, and `tests`.

The commands below must be run from inside the `Nocturne_Game_Companion` folder, not from the folder above it.

---

# macOS instructions

## 2. Check Python

1. Open **Terminal**. You can find it using Spotlight Search.
2. Type the following command and press Return:

```bash
python3 --version
```

If Python 3.10 or newer is shown, continue. If Python is missing or too old, install a current Python 3 release from [python.org](https://www.python.org/downloads/macos/) and reopen Terminal.

## 3. Move into the project folder

An easy way to do this is to type `cd ` (include the space) into Terminal, drag the `Nocturne_Game_Companion` folder from Finder into the Terminal window, and press Return. Alternatively, use a command such as:

```bash
cd ~/Documents/Nocturne_Games_Final_Deliverables/Nocturne_Game_Companion
```

Adjust the path if you extracted the project somewhere else. Check that you are in the right folder by running:

```bash
ls
```

You should see `app.py` and `requirements.txt` in the output.

## 4. Create a virtual environment and install dependencies

Run these commands in Terminal:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

When the virtual environment is active, Terminal usually shows `(.venv)` at the start of the command prompt. You only need to create the environment once. On later runs, open Terminal, return to the project folder, and run `source .venv/bin/activate`.

## 5. Start the web application

With the virtual environment active and Terminal in the project folder, run:

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. Leave Terminal open while you use the app. To stop the server, return to Terminal and press **Control+C**.

The SQLite database is created in the project folder and initialized by the application on first run.

## 6. Enable AI recommendations (optional)

You need your own valid OpenAI API key for live AI recommendations. To avoid saving the key in shell history, prompt for it in the same Terminal window before starting the application:

```bash
printf "OpenAI API key: "
read -s OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
python app.py
```

Keep the key private, and do not put it in source code or submit it in your project ZIP. This environment variable applies to that Terminal session. If you already started the app, stop it with Control+C and restart it after setting the key.

If you do not set a key, the catalog and other non-AI features should still be available; the AI feature will report that setup is needed.

---

# Windows instructions

These steps use **Windows PowerShell**.

## 2. Check Python

1. Open the Start menu and search for **PowerShell**.
2. Run:

```powershell
py --version
```

If Python 3.10 or newer is shown, continue. If the command is unavailable or Python is too old, install a current Python 3 release from [python.org](https://www.python.org/downloads/windows/), then reopen PowerShell. During installation, enable the option to add Python to PATH if offered.

## 3. Move into the project folder

In PowerShell, change directory to the extracted `Nocturne_Game_Companion` folder. For example:

```powershell
cd "$HOME\Documents\Nocturne_Games_Final_Deliverables\Nocturne_Game_Companion"
```

Adjust the path to match where you extracted the files. Confirm that the folder contains the application and requirements file:

```powershell
Get-ChildItem
```

You should see `app.py` and `requirements.txt` in the output.

## 4. Create a virtual environment and install dependencies

Run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks the activation script because script execution is disabled, you can allow scripts only for the current PowerShell process, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

This setting applies only to the current PowerShell session. On later runs, open PowerShell, return to the project folder, and run ` .\.venv\Scripts\Activate.ps1` again. You only need to create the virtual environment once.

## 5. Start the web application

With the virtual environment active and PowerShell in the project folder, run:

```powershell
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. Leave PowerShell open while you use the app. To stop the server, return to PowerShell and press **Ctrl+C**.

The SQLite database is created in the project folder and initialized by the application on first run.

## 6. Enable AI recommendations (optional)

You need your own valid OpenAI API key for live AI recommendations. In the same PowerShell window, prompt for the key before starting the application:

```powershell
$env:OPENAI_API_KEY = Read-Host "OpenAI API key"
python app.py
```

Keep the key private, and do not put it in source code or submit it in your project ZIP. This environment variable applies to that PowerShell session. If the app is already running, stop it with Ctrl+C and restart it after setting the key.

Without a key, the catalog and other non-AI features should still be available; the AI feature will report that setup is needed.

---

# Run the automated tests (macOS and Windows)

Run the tests from the project folder with the virtual environment activated.

```bash
python -m unittest discover -s tests -v
```

This test suite checks the Flask application, filtering and recommendation behavior, session validation, and prototype behavior. Tests that require a local Racket installation may be skipped if Racket is not installed.

## Optional: install Racket and test the DSLs

Install Racket from [racket-lang.org](https://racket-lang.org/). After installation, open a **new** Terminal or PowerShell window and check that the Racket command-line tools are available:

```bash
racket --version
raco --version
```

Return to the project folder, activate the Python virtual environment if needed, and run:

```bash
raco test DSL_1.rkt DSL_2.rkt prototypes/functional.rkt
```

If `raco` is not recognized, confirm that Racket is installed and that its command-line tools are on your PATH, then reopen the terminal.

# Project structure

- `app.py` — Flask routes, SQLite access, paradigm components, Racket bridge, and AI endpoint.
- `app/templates/index.html` — web page template.
- `app/static/style.css` — web application styles.
- `prototypes/imperative.py` — imperative filtering and ranking prototype.
- `prototypes/object_oriented.py` — object-oriented `Game` and `GameCatalog` prototype.
- `prototypes/functional.rkt` — functional filtering/sorting prototype with tests.
- `prototypes/declarative.sql` — declarative SQL query prototype.
- `DSL_1.rkt` — NightOwl game-preference DSL.
- `DSL_2.rkt` — SessionGuard gaming-session validation DSL.
- `tests/` — automated Python tests.
- `requirements.txt` — Python package dependencies.

# How the four paradigms are used

- **Imperative:** Flask request handling, input parsing, validation, and error handling.
- **Object-oriented:** `Game` and `GamingSession` models organize related data and behavior.
- **Functional:** recommendation logic filters and sorts catalog data without mutating the input collection.
- **Declarative:** SQLite queries specify which records and aggregates to return without describing each processing step.

# Troubleshooting

- **`python` or `python3` is not found:** Install Python 3.10+ and reopen the terminal. On Windows, try `py` instead of `python` when creating the environment.
- **`No module named flask` or another missing package:** Activate `.venv` and run `python -m pip install -r requirements.txt` again.
- **Port 5000 is already in use:** Stop the other application using that port, then restart this app.
- **AI feature asks for an API key:** Set `OPENAI_API_KEY` in the same terminal session before launching or restarting the app.
- **Racket commands are not found:** Install Racket, confirm `racket` and `raco` are on PATH, and open a new terminal.
- **App does not open in the browser:** Make sure `python app.py` is still running and use `http://127.0.0.1:5000`.

# Security and project limitations

This is a class project intended for local demonstration, not a production deployment. Do not publish API keys or secrets. The app uses a randomly generated session secret unless `FLASK_SECRET_KEY` is configured. Debug mode is off by default; set `FLASK_DEBUG=1` only for local development. Before a public deployment, configure a persistent secure Flask secret key, keep debug mode disabled, review security and privacy controls, and perform full end-to-end tests of the live OpenAI API and Racket bridge. AI recommendations should be checked by a person and should not be treated as guaranteed facts.