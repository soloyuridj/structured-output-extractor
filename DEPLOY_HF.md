# Deploy to Hugging Face Spaces

The app is already configured for Spaces — the `README.md` frontmatter tells HF
to run `ui/streamlit_app.py` with the Streamlit SDK. You just need to create the
Space and push.

## Prerequisites
- A free account at https://huggingface.co
- Your `ANTHROPIC_API_KEY`

---

## Step 1 — Create the Space
1. Go to https://huggingface.co/new-space
2. **Owner**: your username · **Space name**: `structured-output-extractor`
3. **SDK**: **Streamlit**
4. **Hardware**: `CPU basic` (free) — this app needs no GPU
5. **Visibility**: Public (for portfolio) or Private
6. Click **Create Space**

## Step 2 — Add your API key as a secret
In the new Space: **Settings → Variables and secrets → New secret**
- Name: `ANTHROPIC_API_KEY`
- Value: your key

The app reads it via `os.getenv` — never commit the key.

## Step 3 — Push the code

HF gives you a git repo for the Space. From the project folder:

```bash
cd "Desktop/Vibe Coding/structured-output-extractor"

# authenticate git with HF (uses an access token as the password)
#   create a token at https://huggingface.co/settings/tokens (role: write)

git remote add space https://huggingface.co/spaces/<your-username>/structured-output-extractor
git add -A
git commit -m "Deploy Structured Output Extractor"
git push space main
```

> If the push is rejected because the Space already has a commit, run
> `git pull space main --allow-unrelated-histories` first, then push.

The Space builds automatically (installs `requirements.txt`, launches Streamlit).
In ~1–2 minutes your live link is ready:
`https://huggingface.co/spaces/<your-username>/structured-output-extractor`

---

## Alternative — no git (web upload)
On the Space page: **Files → Add file → Upload files**, drag the whole project
folder **except** `.venv/`, `.git/`, and `.env`. Same result, slower.

## After deploy
- Test with the built-in samples (invoice / job listing / email).
- ⚠️ Use only the fake `samples/` data on a public Space — never real company
  documents.
- Put the live link in your CV / LinkedIn / GitHub repo description.
