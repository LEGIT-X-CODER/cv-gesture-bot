# Quick Start Guide - Dusre Laptop Mein Setup

## Method 1: Automated Setup (Windows)

1. **Files copy karo**: Purane laptop se yeh files copy karo:
   - `HUD.py`
   - `requirements.txt`
   - `setup.bat` (optional, but helpful)

2. **Double-click karo**: `setup.bat` file par double-click karo
   - Yeh automatically virtual environment create karega
   - Sab libraries install kar dega

3. **Run karo**: `run.bat` file par double-click karo

## Method 2: Manual Setup (Sab Platforms)

### Step 1: Python Check
```bash
python --version
```
Python 3.8-3.12 hona chahiye

### Step 2: Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# OR
source venv/bin/activate     # Mac/Linux
```

### Step 3: Install Libraries
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Run Code
```bash
python HUD.py
```

## Files Jo Copy Karne Hain

✅ **Must Copy:**
- `HUD.py` - Main code
- `requirements.txt` - Library versions

✅ **Helpful (Optional):**
- `README.md` - Detailed instructions
- `setup.bat` - Windows auto-setup
- `run.bat` - Windows quick run
- `QUICK_START.md` - Yeh file

## Common Issues

### Python nahi mil raha?
- Python install karo: https://www.python.org/downloads/
- Install time par "Add to PATH" check karo

### Libraries install nahi ho rahi?
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Camera nahi chal rahi?
- Code mein line 98: `cap = cv2.VideoCapture(0)` ko `cap = cv2.VideoCapture(1)` try karo
- Camera permissions check karo

---

**That's it! Simple hai! 🎯**


