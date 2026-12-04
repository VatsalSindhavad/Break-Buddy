# Break Buddy

A local Next.js + Python prototype for a match-aware cricket break companion. All match data is illustrative; it is not connected to live scores.

## Requirements

- Node.js 20.9 or newer
- Python 3.10 or newer

## Run locally

From PowerShell in the **Dream 11** folder, start both services with:

```powershell
.\start-demo.ps1
```

Then open http://127.0.0.1:3001. Startup logs are written under `.local-logs`.

If you prefer two terminals instead:

**Terminal 1 — Python match service**

```powershell
python -m backend.server
```

**Terminal 2 — Next.js app**

```powershell
npm install
npm run dev
```

Next.js proxies `/api/*` requests to Python on port 8000.

## Try the demo

Choose a 1, 3, or 5 minute break and start it to advance the sample feed automatically every five seconds. A four, six, or wicket produces a match pulse with the changed score. You can also advance one ball manually. The chase stops at 20 overs, when a result is decided, or when the break timer ends. Reset replays Bangladesh 132/4 after 15.2 overs, chasing India's 180. A first-visit intro explains the demo and can be dismissed.

The Python service uses only the standard library. Its transparent match-pressure estimate uses the current required run rate, wickets, and balls remaining; it does not predict the next ball or guarantee a safe time to step away. The local ball feed is simulated, not an external AI model or live sports feed. In a connected version, a licensed live feed would drive the alerts automatically.

## Publish for assignment review

The root `render.yaml` prepares a free Render Blueprint with a public Python API and a Next.js web service in Singapore. To publish it, first push this folder to a GitHub repository, then create a new Blueprint in Render and connect that repository. Render will build both services and provide an `onrender.com` frontend URL for the assignment form. Free services sleep after 15 minutes without traffic, so the first load may take about a minute.

Do not submit the local `127.0.0.1` address; it only works on the development computer.
