# NewProject

AQI project structure with data, models, notebooks, and app modules.

## How To Run

### 1. Open project folder

```powershell
Set-Location "c:\Users\suraj\OneDrive\Documents\AQI_project\zNewProject"
```

### 2. Create and activate virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked by PowerShell policy, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Run the Streamlit app

Important: your code uses relative paths like `../data/...`, so run from the `app` folder.

```powershell
Set-Location app
streamlit run Streamlit_App.py
```

### 5. Run prediction script (optional)

```powershell
Set-Location app
python predict.py
```

### 6. Stop app and deactivate environment

Press `Ctrl + C` in terminal to stop Streamlit, then run:

```powershell
deactivate
```
