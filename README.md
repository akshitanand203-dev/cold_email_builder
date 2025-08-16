
# Cold Email Builder (FastAPI)

Generate tailored cold emails from a web UI or JSON API.

## Quickstart

```bash
# 1) Create & activate venv (optional)
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2) Install deps
pip install -r requirements.txt

# 3) Run the app
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 to use the UI.

## API

**POST** `/generate`

Request JSON:
```json
{
  "company": "Maruti Suzuki",
  "role": "Data Scientist",
  "recipient_name": "Pritam",
  "company_focus": "connected vehicles",
  "opener_type": "contextual",
  "tone": "neutral",
  "template": "data_scientist",
  "achievements": ["Built GPT-4 NIC Code Finder", "Trained CAPTCHA model"],
  "bulleted_achievements": true,
  "cta": "standard",
  "add_ps": true,
  "ps_text": "Happy to share a brief Loom demo if useful.",
  "sender_name": "Akshit Anand",
  "phone": "+91 9205545406",
  "include_links": false,
  "github": "https://github.com/akanand03",
  "linkedin": "https://linkedin.com/in/akshit-anand",
  "include_email": false,
  "sender_email": ""
}
```

Response JSON:
```json
{
  "subjects": ["...", "...", "..."],
  "body": "full email body..."
}
```

## Docker

```bash
docker build -t cold-email-builder .
docker run -p 8000:8000 cold-email-builder
```

## Notes
- Defaults are pre-filled for your profile. Adjust in the UI or via request body.
- All logic is offline; no external APIs required.
