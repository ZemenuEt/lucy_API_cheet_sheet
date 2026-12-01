# Lucy API access — cheat sheet

Run AI phone calls from your own platform. This repository has a short guide to what API access
gives you and the **Partner Call Console**, a small website that uses it the way your own product
would.

---

## What you get

| | |
|---|---|
| **One key, all your companies** | An API key belongs to your partner account and works for every company you manage |
| **Companies** | List them, create new ones |
| **Agents** | Agents are set up for you on the platform; you pick which one handles each call |
| **Phone numbers** | Connect your own SIP trunk or a Twilio number; choose the agent that answers and the one that calls out |
| **Calls now** | Ring someone right away with any agent, passing details the agent can use (first name, appointment, …) |
| **Scheduled calls** | Call at a set time, only within calling hours, with retries, voicemail handling and callbacks |
| **Batch calls** | Call a list of people, several at once, and pause / resume / stop it |
| **Incoming calls** | See calls to your numbers and end them |
| **Live transfer** | Ring a person into a live call; the agent leaves when they answer |
| **Website calls** | A visitor on your site talks to an agent from the browser |
| **Call history** | Every call with its recording, transcript and analysis answers |
| **Contacts** | Keep people and do-not-call lists |
| **Events** | Signed notifications to your server as calls ring, connect, end and get analysed |

What your keys may do is set per partner account. The full API reference (requests, fields, events,
errors) is on the partner portal's **API access** page, under **Guide**.

---

## Getting access

| Step | Where | What |
|---|---|---|
| 1 | Your account manager | turns on API access for your partner account |
| 2 | Partner portal → API access → API keys | **Create key**, copy it right away: it is shown once |
| 3 | Partner portal → API access → Events | enter your events address (https), copy the **signing secret** |
| 4 | Your server | put them in `.env`, never in code or in a web page |

---

## Run the Partner Call Console

Python 3, standard library only: nothing to install.

```bash
cp .env.example .env      # fill it in (table below)
python server.py          # then open http://127.0.0.1:8790 (or the PORT you set)
```

| Setting in `.env` | Where to get it |
|---|---|
| `LUCY_API_BASE` | partner portal → API access → Base address |
| `LUCY_API_KEY` | partner portal → API access → API keys → Create key |
| `LUCY_WEBHOOK_SECRET` | partner portal → API access → Events → Signing secret |
| `LUCY_COMPANY_ID` | optional: the company the console opens with |
| `LUCY_AGENT_ID` | optional: the agent the console opens with |
| `PORT` | where the console listens (default 8790) |

---

## What the console shows

| Section | What you can do |
|---|---|
| 1. Companies | see your companies, create one, pick its agent |
| 2. Call someone now | **Real call** or **Test call**; answer a test call in the browser and talk to the agent; hang up; transfer |
| 3. Schedule a call | real or test, with calling hours and retry waits |
| 4. Batch call | a list of numbers, several at once; follow each person's result |
| 5. Calls placed | every call you placed, its status and outcome; cancel |
| Call history | **Real calls** / **Web test calls**; open one for its recording, transcript and analysis |
| 6. Incoming calls | calls to the company's numbers |
| 7. Phone numbers | connect a SIP trunk or a Twilio number, choose its agents, remove it |
| 8. Events | signed events as they arrive, with a ✔ when the signature checks out |

**Test calls** dial nothing and talk to the real agent, where test calls are available.
The page lists the test numbers next to the buttons.

**Events**: the console receives them at `/webhook`. Your events address must be a public https address,
so point a tunnel at `http://127.0.0.1:<PORT>/webhook` and enter the tunnel's https address in the
partner portal.

---

## Files

| File | What |
|---|---|
| `index.html` | the console page |
| `server.py` | serves the page, adds your key to every request, checks the signature on every event |
| `.env.example` | the settings to fill in; copy it to `.env` |
| `.gitignore` | keeps `.env` out of git |

---

## Keep it safe

- The key stays on your server: the page only talks to `server.py`, never straight to the API.
- `.env` holds your key and signing secret: never commit it, never put it in a page.
- Lost a key or think it leaked? Delete it on the partner portal and create a new one.
- Only trust events whose signature checks out with your signing secret.
