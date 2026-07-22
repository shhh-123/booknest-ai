# BookNest AI — Backend

A minimal Express server that keeps your Gemini API key on the server and streams
chat responses to the frontend as they're generated.

## Setup

```bash
cd booknest-backend
npm install
cp .env.example .env
```

Open `.env` and paste in your Gemini API key (from https://aistudio.google.com/app/apikey):

```
GEMINI_API_KEY=your_gemini_api_key_here
```

## Run it

```bash
npm start
```

Server runs on `http://localhost:3000` by default.

Check it's alive:

```bash
curl http://localhost:3000/api/health
```

## The one endpoint

`POST /api/chat`

Request body:
```json
{
  "message": "I want something dark and thrilling",
  "history": [
    { "role": "user", "content": "hi" },
    { "role": "assistant", "content": "Hi! What genre are you in the mood for?" }
  ]
}
```

`history` is optional — pass the prior turns of the conversation so Gemini has context.
The response is **plain text streamed in chunks** (not JSON) — read it progressively on
the frontend instead of waiting for the full body. Example frontend fetch:

```js
const res = await fetch("http://localhost:3000/api/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message, history }),
});

const reader = res.body.getReader();
const decoder = new TextDecoder();
let fullText = "";

while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  fullText += decoder.decode(value, { stream: true });
  // render fullText to the UI here, on every chunk
}
```

## Notes

- The API key never reaches the browser — only this server holds it, read from the
  `GEMINI_API_KEY` environment variable.
- `.env` is git-ignored so the key won't end up in version control.
- Swap `GEMINI_MODEL` in `.env` if you want a different Gemini model.

## Next steps (not done yet)

- Wire the `index.html` frontend to call this endpoint instead of the local keyword
  matcher.
- Deploy to AWS (App Runner is the simplest option for a small Node server like this)
  with `GEMINI_API_KEY` set as an environment variable in the App Runner config, not in
  the repo.
