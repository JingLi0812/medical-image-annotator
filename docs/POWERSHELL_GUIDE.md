# Running on Windows PowerShell

Quick tips for running the app from PowerShell.

## Quick start

```powershell
# Go to the project folder
cd d:\YFD\BaiduSyncdisk\李静2026CSC\medical-image-annotator

# Then do ONE of these:
.\run.bat                    # Easiest - just use the script
venv\Scripts\python main.py  # Or run Python directly
```

## Important: The `.\` prefix

PowerShell has a security feature that stops running scripts from the current folder. So if you try this:

```powershell
run.bat  # This won't work!
```

You'll get an error. Always use the dot-slash prefix instead:

```powershell
.\run.bat  # This works
```

Same goes for any file in the current directory - use `.\` before it.

## Common commands

### Managing the virtual environment

```powershell
# Activate it
venv\Scripts\Activate.ps1

# Deactivate when done
deactivate

# Check Python version
python --version

# See what's installed
pip list

# Install something new
pip install something
```

### Moving around

```powershell
# Where am I?
pwd

# List files
ls

# Change folder
cd medical-image-annotator
```

### Testing and debugging

```powershell
# Run verification
python test_setup.py

# View recent log messages
Get-Content logs\medical_annotator.log -Tail 50

# Follow logs in real-time
Get-Content logs\medical_annotator.log -Wait
```

## Troubleshooting

### "Command not found"

```
The command 'run.bat' is not recognized
```

**Fix**: Add `.\` before the filename:
```powershell
.\run.bat
```

### "Path not found"

```
Cannot find a part of the path
```

**Fix**: Make sure you're in the right folder:
```powershell
# Check where you are
pwd

# Go to project folder
cd d:\YFD\BaiduSyncdisk\李静2026CSC\medical-image-annotator

# List files to confirm
ls run.bat
```

### Python not found

```
'python' is not recognized
```

**Fix**: Use the Python from inside the virtual environment:
```powershell
# Use this
venv\Scripts\python --version

# Or activate venv first
venv\Scripts\Activate.ps1
python --version
```

## Recommended workflow

**First time using it:**
```powershell
cd medical-image-annotator
venv\Scripts\Activate.ps1
python test_setup.py
python main.py
```

**Every other time:**
```powershell
cd medical-image-annotator
.\run.bat
```

**For development:**
```powershell
venv\Scripts\Activate.ps1
python main.py
```

## Optional: Make it easier

### Create a shortcut command

```powershell
# Temporary (just this session)
Set-Alias start-annotator "d:\YFD\BaiduSyncdisk\李静2026CSC\medical-image-annotator\run.bat"

# Then just use it
start-annotator
```

To make it permanent, edit your PowerShell profile:
```powershell
# Open your profile file
notepad $PROFILE

# Add this line:
# Set-Alias start-annotator "d:\YFD\BaiduSyncdisk\李静2026CSC\medical-image-annotator\run.bat"
```

## Quick reference

| What you want | Command |
|---|---|
| Run the app | `.\run.bat` |
| Activate venv | `venv\Scripts\Activate.ps1` |
| Check Python | `python --version` |
| List packages | `pip list` |
| View logs | `Get-Content logs\medical_annotator.log -Tail 50` |
| Open folder | `Invoke-Item .` |

## That's it

Most of the time you'll just run `.\run.bat` and be good to go. The `.\` prefix is the main thing to remember when running files from PowerShell.
