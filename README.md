# Smart HR — Resume Screener & Interview Guide

An AI tool that takes a job description and a batch of resumes, ranks them by
relevance using classical ML (TF-IDF + Cosine Similarity), and generates
custom interview questions for the top candidates using a cloud LLM (OpenAI
or Gemini).

This README is written so you can go from a fresh desktop to a running app
with no prior setup, even if you've never used Python before.

---

## 1. What's in this project

```
resume-screener/
├── app.py                          # Streamlit UI — the app you actually run
├── config.py                       # Loads API keys / settings from .env
├── requirements.txt                # Python package list
├── .env.example                    # Template for your API key config
├── .gitignore
├── src/
│   ├── pdf_parser.py                # Extracts & cleans text from PDF resumes
│   ├── matcher.py                   # TF-IDF + Cosine Similarity ranking
│   └── llm_insights.py              # Calls OpenAI/Gemini for skill gaps + questions
├── sample_data/
│   ├── sample_job_description.txt   # A ready-made JD to test with
│   └── generate_sample_resumes.py   # Generates 3 fake resume PDFs to test with
└── tests/
    └── test_pipeline.py             # Sanity tests that don't need an API key
```

---

## 2. Prerequisites

You need **Python 3.9 or newer** installed.

- **Windows:** Download from [python.org/downloads](https://www.python.org/downloads/). During install, **check the box "Add Python to PATH"**.
- **Mac:** Run `python3 --version` in Terminal. If missing, install from [python.org](https://www.python.org/downloads/) or via Homebrew: `brew install python`.
- **Linux:** Usually pre-installed. Verify with `python3 --version`.

To check your install, open a terminal (Command Prompt / PowerShell on Windows, Terminal on Mac/Linux) and run:

```bash
python --version
```

(On Mac/Linux this may need to be `python3 --version`.)

---

## 3. Setup — step by step

### Step 1: Unzip the project

Unzip the file you downloaded anywhere convenient, e.g. your Desktop. You should end up with a folder called `resume-screener`.

### Step 2: Open a terminal inside the project folder

- **Windows:** Open the `resume-screener` folder in File Explorer, click the address bar, type `cmd`, press Enter.
- **Mac:** Right-click the `resume-screener` folder → Services → "New Terminal at Folder" (or open Terminal and `cd` into it).
- **Linux:** Right-click inside the folder → "Open Terminal Here" (or `cd` manually).

Verify you're in the right place:

```bash
cd path/to/resume-screener
```

### Step 3: Create a virtual environment

This keeps this project's packages separate from the rest of your system.

```bash
python -m venv venv
```

Activate it:

- **Windows (Command Prompt):** `venv\Scripts\activate`
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **Mac/Linux:** `source venv/bin/activate`

You'll know it worked because your terminal prompt now starts with `(venv)`.

> You'll need to repeat this activation step every time you open a new terminal to run the app — but you only need to create the venv once.

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

This installs Streamlit, PyMuPDF, scikit-learn, pandas, and the OpenAI/Gemini SDKs. It takes 1-3 minutes depending on your internet connection.

### Step 5: Get an API key

Pick **one** provider:

**Option A — OpenAI (recommended, simplest)**
1. Go to [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Sign up / log in, click "Create new secret key"
3. Copy the key (starts with `sk-...`) — you won't be able to see it again
4. Note: OpenAI requires adding billing details; costs for this app are a fraction of a cent per resume with `gpt-4o-mini`

**Option B — Google Gemini (has a free tier)**
1. Go to [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Sign in with a Google account, click "Create API key"
3. Copy the key

### Step 6: Configure your `.env` file

In the project folder, copy `.env.example` to a new file named `.env`:

- **Windows:** `copy .env.example .env`
- **Mac/Linux:** `cp .env.example .env`

Open `.env` in any text editor (Notepad, TextEdit, VS Code) and fill in:

```ini
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-4o-mini
```

(If using Gemini instead, set `LLM_PROVIDER=gemini` and fill in `GEMINI_API_KEY` instead.)

Save the file. **Never share this file or commit it to GitHub** — it contains your private key.

### Step 7: (Optional but recommended) Generate sample data to test with

This creates 3 fake resume PDFs so you can try the app immediately without needing real resumes:

```bash
python sample_data/generate_sample_resumes.py
```

This creates a `sample_data/resumes/` folder with 3 PDFs of varying relevance to the included sample job description.

### Step 8: Run the sanity tests (optional, takes a few seconds)

```bash
python tests/test_pipeline.py
```

You should see `All tests passed.` This checks the parsing and ranking logic without needing your API key.

### Step 9: Launch the app

```bash
streamlit run app.py
```

Your browser should automatically open to `http://localhost:8501`. If it doesn't, open that URL manually.

---

## 4. Using the app

1. Paste a job description into the left box (or open `sample_data/sample_job_description.txt` and paste its contents in).
2. Upload one or more resume PDFs on the right (or use the ones in `sample_data/resumes/` if you ran Step 7).
3. Click **Rank Candidates**. You'll see a ranked table and bar chart of match scores.
4. Expand any candidate and click **Generate AI Insights** to get missing skills and tailored interview questions (requires your API key to be set up).
5. If you don't have an API key configured yet, you can still click **Quick keyword gaps (no API needed)** for a free, instant fallback.

---

## 5. Stopping the app / running it again later

- To stop: go back to the terminal and press `Ctrl + C`.
- To run again later: open a terminal in the project folder, activate the venv (Step 3's activation command), then run `streamlit run app.py`. You don't need to reinstall anything.

---

## 6. Troubleshooting

| Problem | Likely fix |
|---|---|
| `'streamlit' is not recognized` / `command not found` | Your venv isn't activated. Re-run the activation command from Step 3. |
| `pip install` fails with permission errors | Make sure your venv is activated (prompt shows `(venv)`). Don't use `sudo pip install`. |
| App opens but says "No API key found" | Check that `.env` exists (not still named `.env.example`) and that the key is pasted correctly with no extra spaces or quotes. |
| "Could not read" warning on a PDF | The file is likely corrupted, password-protected, or not actually a PDF. Try opening it normally first. |
| "Likely scanned/image-based PDF" warning | The PDF has no extractable text layer (it's an image of a resume, not real text). This app doesn't include OCR yet — see Future Scope below. |
| LLM insights return a JSON parsing error | Occasionally happens if the model adds extra text. Click "Generate AI Insights" again — it usually succeeds on retry. |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` instead. |

---

## 7. How it works (under the hood)

1. **Parsing** — `src/pdf_parser.py` uses PyMuPDF to extract raw text from each uploaded PDF, then cleans whitespace and stray characters.
2. **Matching** — `src/matcher.py` builds a TF-IDF vector space from the job description and all resumes, then ranks resumes by cosine similarity to the JD. This is pure classical ML — no API calls, runs in milliseconds even on modest hardware.
3. **AI Insight** — `src/llm_insights.py` sends the top resume's text and the JD to your chosen LLM with a structured prompt, asking for missing skills and 3 interview questions back as JSON.
4. **UI** — `app.py` (Streamlit) ties it all together: file upload, ranking table, chart, and per-candidate insight generation, with results cached in session state so you don't burn API calls by re-running the UI.

---

## 8. Future Scope

Ideas for extending this project further:

- **Semantic matching:** Replace/augment TF-IDF with sentence-transformer embeddings (e.g. `all-MiniLM-L6-v2`) so the matcher understands meaning, not just exact word overlap (e.g. "led a team" matching "management experience").
- **OCR support:** Add Tesseract or a cloud OCR API to handle scanned/image-based resume PDFs, which currently return no usable text.
- **Structured field extraction:** Pull out name, years of experience, education, and skills into a proper schema instead of relying purely on full-text similarity.
- **Bias mitigation:** Strip names, photos, and graduation years before scoring, and audit score distributions for fairness — a well-known concern in automated resume screening.
- **Explainability:** Highlight which specific JD keywords or phrases drove a resume's score, so recruiters can trust and verify the ranking rather than treating it as a black box.
- **Persistent storage:** Add SQLite/Postgres so recruiters can track candidates across multiple job openings over time instead of starting fresh each session.
- **Recruiter feedback loop:** Let recruiters thumbs up/down rankings to fine-tune scoring weights over time.
- **ATS integration:** Expose this as an API that plugs into existing Applicant Tracking Systems instead of running as a standalone tool.
- **Self-hosted LLM option:** Swap the cloud API for a local open-source model (Llama, Mistral) via Ollama to cut recurring API costs at scale and keep resume data fully on-premises.

---

## 9. Notes on cost and privacy

- Classical ranking (Steps 1-3 of the pipeline above) makes **zero** API calls and costs nothing.
- AI Insights make one API call per candidate, only when you click "Generate AI Insights" — nothing is sent to the LLM provider until you explicitly request it.
- Resume text is sent to whichever LLM provider you configure (OpenAI or Google). Review their respective data usage policies before using this with real candidate data, especially in regulated hiring contexts.
