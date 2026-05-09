---
wave: 2
depends_on: [01]
files_modified:
  - .gitignore
  - .env
autonomous: false
---

# Plan 02: Git Security Configuration

## Goal
Create .gitignore to prevent future secret leaks and create production .env file with rotated keys.

## Tasks

### Task 2.1: Create .gitignore file
<read_first>
- D:\jarvis\.planning\phases\00-security-fixes-urgent\00-RESEARCH.md (lines 206-226 for .gitignore structure)
</read_first>

<action>
Create D:\jarvis\.gitignore with the following content:

```gitignore
# Environment variables (secrets)
.env
.env.local

# Google OAuth credentials
credentials.json
token.json

# Python cache
__pycache__/
*.pyc
*.pyo
*.pyd

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```
</action>

<acceptance_criteria>
- .gitignore file exists at D:\jarvis\.gitignore
- File contains `.env` entry
- File contains `.env.local` entry
- File contains `credentials.json` entry
- File contains `token.json` entry
- File contains Python cache patterns (__pycache__/, *.pyc, *.pyo, *.pyd)
- File ends with newline
</acceptance_criteria>

### Task 2.2: Create production .env file with rotated keys
<read_first>
- D:\jarvis\.planning\phases\00-security-fixes-urgent\00-CONTEXT.md (lines 36-62 for key rotation decisions)
- D:\jarvis\.planning\phases\00-security-fixes-urgent\00-RESEARCH.md (lines 156-176 for .env structure)
</read_first>

<action>
Create D:\jarvis\.env with the following structure (user will manually add rotated keys):

```bash
# OmniRoute API Configuration
OMNIROUTE_TOKEN=PLACEHOLDER_ROTATE_THIS_KEY

# WeatherAPI Configuration
WEATHER_API_KEY=PLACEHOLDER_ROTATE_THIS_KEY
```

NOTE: This task creates the file structure. The actual key rotation (obtaining new keys from OmniRoute and WeatherAPI dashboards) will be done manually by the user in the next plan, as it requires web dashboard access.
</action>

<acceptance_criteria>
- .env file exists at D:\jarvis\.env
- File contains OMNIROUTE_TOKEN= line
- File contains WEATHER_API_KEY= line
- File has proper structure with comments
- File does NOT contain old exposed secrets (sk-9bbd05320a0d5052 or 2cd10ba382484cd38a6165533260605)
</acceptance_criteria>

### Task 2.3: Verify .gitignore is working
<read_first>
- D:\jarvis\.gitignore
</read_first>

<action>
Run git commands to verify .gitignore prevents tracking of sensitive files:

```bash
cd D:\jarvis
git check-ignore .env && echo "PASS: .env is ignored by git" || echo "ERROR: .env not ignored"
git check-ignore credentials.json && echo "PASS: credentials.json is ignored" || echo "ERROR: credentials.json not ignored"
git check-ignore token.json && echo "PASS: token.json is ignored" || echo "ERROR: token.json not ignored"
```
</action>

<acceptance_criteria>
- `git check-ignore .env` exits with code 0 (file is ignored)
- `git check-ignore credentials.json` exits with code 0
- `git check-ignore token.json` exits with code 0
- `git status` does NOT show .env as untracked file
- `git status` shows .gitignore as untracked file (ready to be committed)
</acceptance_criteria>

## Verification

### Build/Compile
Not applicable (configuration files only).

### Tests
```bash
cd D:\jarvis

# Test 1: Verify .gitignore exists and has correct entries
test -f .gitignore && grep -q "^\.env$" .gitignore && echo "PASS: .gitignore contains .env"

# Test 2: Verify .env exists
test -f .env && echo "PASS: .env file created"

# Test 3: Verify .env does not contain old secrets
! grep -F "sk-9bbd05320a0d5052" .env && echo "PASS: No old OmniRoute token in .env"
! grep -F "2cd10ba382484cd38a6165533260605" .env && echo "PASS: No old Weather key in .env"

# Test 4: Verify git ignores .env
git check-ignore .env && echo "PASS: .env is ignored by git"

# Test 5: Verify .env.example is NOT ignored (should be tracked)
! git check-ignore .env.example && echo "PASS: .env.example is tracked"
```

## Must-Haves
- .gitignore created with .env, credentials.json, token.json entries
- .env file created with placeholder structure
- Git correctly ignores .env and credentials files
- .env.example remains trackable (not ignored)
