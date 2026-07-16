# Push this repo to GitHub

The repo is committed locally on branch `main` and ready to push. There is no
`gh` CLI on this machine, so use the web + HTTPS token flow below (no installs
needed).

## Step 1 — Create an empty repo on GitHub
1. Go to https://github.com/new
2. **Repository name**: `structured-output-extractor`
3. **Description**: `Validated JSON from messy text (invoices, job listings, emails) — Claude + Pydantic + FastAPI + Streamlit`
4. Public (portfolio) or Private
5. **Do NOT** tick "Add a README / .gitignore / license" — the repo already has them (avoids a merge conflict)
6. Create repository

## Step 2 — Create a Personal Access Token (used as the git password)
https://github.com/settings/tokens → *Fine-grained tokens* → Generate
- Repository access: only `structured-output-extractor`
- Permissions: **Contents = Read and write**
- Copy the token (you'll paste it when git asks for a password)

## Step 3 — Add the remote and push
```bash
cd "Desktop/Vibe Coding/structured-output-extractor"
git remote add origin https://github.com/<your-username>/structured-output-extractor.git
git push -u origin main
# username = your GitHub username · password = the token from Step 2
```

## Step 4 — Set your git identity (optional but recommended)
So future commits use your name automatically:
```bash
git config --global user.name  "Yuri Avantaggiato"
git config --global user.email "your-github-email@example.com"
```

---

## Security notes (important)
- `.env` is git-ignored and **never** committed. Only `.env.example` (with the
  placeholder `sk-ant-...`) is in the repo.
- A pre-commit hook in `.githooks/` blocks any commit containing a real API key
  or a `.env` file. It is already enabled locally. **After cloning elsewhere,
  re-enable it** with:
  ```bash
  git config core.hooksPath .githooks
  ```
- Keep the repo's GitHub **secret scanning / push protection** ON (default on
  public repos) as a second line of defence.
