# EAT WHAT · 吃什么

[简体中文](README.md) | **English**

A web application that helps individuals and groups decide what to eat.

Save your food preferences, choose home cooking or eating out, and get suggestions based on your current request, meal, location and budget. For group meals, each member submits their requirements. The app combines them into shared recommendations that members can review and revise.

This is a CDS521 group course project. The current version is still being improved.

## Features

| Feature | Current support |
| --- | --- |
| Accounts and profiles | Register and sign in; save likes, dislikes, spice preferences, food exclusions, allergies and a self-entered calorie target |
| Personal recommendations | Combine saved preferences with the current meal request; support follow-up changes |
| Home cooking | Generate recipes, steps and shopping lists based on available ingredients, pantry items, equipment, time and whether extra purchases are allowed |
| Eating out | Suggest common meals and ordering combinations for dine-in, takeaway or delivery; no restaurant ordering integration |
| Group meals | Create rooms, join with an invitation code, submit individual requirements and share results |
| Shared revisions | Any member can generate or revise once at least two people have joined and everyone has submitted; one active generation per room |
| Live progress | Show preparation, generation, validation, and any repair or translation stages; display recommendations after validation |
| History and languages | View past recommendations; Chinese and English interfaces and result translation, while retaining the original Chinese records |

“Three directions” means three alternative meal plans. Users choose one plan, which may include a main meal and suitable sides. They are not expected to eat all three plans. Fewer plans may be returned when candidates are limited or a specific dish is requested.

## Project Contribution

Asking a model directly can also produce meal suggestions. This project focuses on the everyday workflow: saving preferences, reading the current request, collecting multiple members’ requirements, checking outputs, sharing results and making further changes. This reduces repeated input and manual copying of other people’s information.

For example, three friends may want a meat-focused meal, avoid spicy food and exclude a particular ingredient. After each person submits their requirements, any member can generate a shared plan. If a member updates their requirements, the previous plan is marked as needing an update.

The app uses an existing model API. It does not train a foundation model or use an autonomous AI agent that plans tasks and selects tools. The contribution lies in requirement integration, candidate filtering, programmatic validation and group coordination.

## Recommendation Workflow

```mermaid
flowchart TD
    A[Sign in and load profile] --> B{Individual or group}
    B -->|Individual| C[Choose cooking or eating out and enter meal requirements]
    B -->|Group| D[Create or join a room and submit individual requirements]
    D --> E[Any member starts after at least two people join and everyone submits]
    C --> F[Prepare requirements and candidates]
    E --> F
    F --> G[Call the Qwen API]
    G --> H[Validate structure, restrictions and meal combinations]
    H -->|Pass| I[Add available nutrition and price references]
    H -->|First failure| J[Request one repair using validation errors]
    J --> H
    H -->|Repair also fails| K[Show an error without displaying the draft]
    I --> L{Are the requirements still current}
    L -->|Yes| M[Display results and share with room members]
    L -->|No| N[Ask users to regenerate with current requirements]
    M --> O[Users decide what to eat or request changes]
    O -->|Revise| F
```

Python handles input preparation, candidate processing and rule checks. The model organizes the recommendations. Each generation uses at most two model calls: an initial call and, when needed, one repair. English translation may require additional calls.

### Recommendation Principles

- Allergies and explicit exclusions take priority. Current requests to include or avoid food take priority over saved preferences.
- Saved preferences guide ranking. Every dish does not have to satisfy every preference, and liking one type of meat does not make it mandatory for every meal.
- Meal, location, time and budget influence the options. Budget expresses the expected variety and dining experience; it does not have to be fully spent or used to inflate dish prices.
- Complete meals such as hotpot or barbecue platters should avoid redundant extra meat mains.
- Eating-out recommendations use the existing catalogue. Requests for an unlisted specific dish receive a coverage notice rather than a different dish presented as a match.
- Follow-up changes apply to the current meal and do not automatically overwrite saved profiles. Members cannot edit another person’s profile.

### Live Progress

The backend sends actual execution stages through Server-Sent Events (SSE). The page shows elapsed time, retains polling as a fallback and restores the task state after a refresh.

The server calculates elapsed time, while the browser advances it using a monotonic timer. This avoids client/server clock differences making a new task appear to have already waited for tens of seconds. The stream carries application progress. Qwen still returns a complete JSON response; internal reasoning and unvalidated drafts are not displayed.

## Data Sources and Limits

| Data | Source and use | Limitation |
| --- | --- | --- |
| Profiles and meal requests | User-entered information for personalization and group coordination | Inputs may be incomplete; changes require resubmission or regeneration |
| Eating-out candidates | Manually curated meal types and tags in `takeout_candidates.py` | Not live menus or a guarantee of local availability |
| Ingredient nutrition | `foods_seed.csv`, used to estimate home-cooked meal calories | An approximate seed table; original sources and page references still need item-by-item verification for the formal report |
| Eating-out calories | Ranges based on assumed common portions in `takeout_nutrition.py` | Product reference assumptions, not restaurant measurements; labelled “for reference only” |
| Prices | Ranges configured by location, currency and meal type in `meal_prices.py` | Not live quotes or market statistics; prices do not directly rise with the user’s budget |
| Recommendations | Generated by the Qwen API from structured requirements and rules | Validation covers defined rules; other semantic errors may remain |

SQLite stores application data such as accounts, sessions, profiles, rooms, submissions, recommendation jobs and translation caches. Meal, nutrition and price reference data come from code or CSV files, rather than all being stored in SQLite.

Home-cooking calories are estimated from recognized ingredients and quantities. When data or units are insufficient, the app reports that it cannot estimate them. Saving a calorie target does not prove that a meal meets it. Eating-out calorie ranges are for reference only. Actual prices, ingredients, portions and allergen conditions must be checked with the restaurant.

## Technology and Structure

- Backend: Python 3.12, FastAPI, SQLite and background thread jobs.
- Frontend: HTML, CSS, vanilla JavaScript and SSE.
- Model: Qwen-compatible API, with `qwen3.8-flash` as the default.
- Output handling: JSON structure and business-rule validation, with one repair when needed.

The application is located in `what-to-eat-render-upload/` in the repository:

```text
what-to-eat-render-upload/
├── webapp/
│   ├── app.py                    # Accounts, rooms, jobs and live progress
│   ├── localization.py           # Result translation
│   └── static/                   # Pages, styles, scripts and images
├── qwen_client.py                # Backend API client
├── qwen_prompt_v14_snapshot.json # Base prompts and output structure
├── meal_generation.py            # Generation, validation, repair and progress
├── meal_prompt.py                # Request-specific prompt assembly
├── meal_validation*.py           # Input and output validation
├── takeout_candidates.py         # Eating-out catalogue and filtering
├── meal_menu.py                  # Meal combinations and redundancy checks
├── meal_context.py               # Meal context
├── meal_region.py                # Location and cuisine
├── meal_budget.py                # Budget and dining expectations
├── meal_prices.py                # Price references
├── meal_nutrition.py             # Home-cooking calorie estimates
├── takeout_nutrition.py           # Eating-out calorie references
├── foods_seed.csv                # Ingredient nutrition seed table
├── test_live_progress.py         # Live progress API tests
├── test_live_progress_ui.js      # Frontend progress and timer tests
└── requirements.txt
```

`v14` in the snapshot filename identifies the base prompt version. Runtime code and validation rules also control the actual behaviour. It does not mean the project is final.

## Run Locally

Install Python 3.12, then open PowerShell in the repository root:

```powershell
cd what-to-eat-render-upload
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# PowerShell 7: enter your own key without displaying it on screen.
$env:QWEN_API_KEY = Read-Host 'Enter your Qwen API key' -MaskInput

.\.venv\Scripts\python.exe -m uvicorn webapp.app:app --host 127.0.0.1 --port 8765 --workers 1
```

Open <http://127.0.0.1:8765>, register an account and save your food preferences. Other terminals can set `QWEN_API_KEY` through system environment variables. Run the application commands from the application directory.

To test group meals locally, sign in to different accounts in a regular and a private browser window. Separate local servers on different computers do not share a database or invitation codes. Cross-device groups must use the same deployed service.

### API and Environment Variables

| Variable | Purpose |
| --- | --- |
| `QWEN_API_KEY` | Your own API key, used only by the backend |
| `QWEN_MODEL` | Optional; defaults to `qwen3.8-flash` |
| `QWEN_BASE_URL` | Optional API base URL override; use the address provided by your account console |
| `EAT_DB_PATH` | Optional SQLite path; defaults to `data/local.sqlite3` |

The current code defaults to `https://maas.qianwenaiapi.com/compatible-mode/v1` for pay-as-you-go access. A key starting with `sk-sp-` selects the Token Plan endpoint configured in the client. Available models and endpoints depend on the account. Set `QWEN_BASE_URL` to override the default if required.

The app reads process environment variables and does not automatically load a `.env` file. Do not put real keys in the README, frontend code or repository.

## Deploy on Render

Use these settings for the current repository structure:

| Setting | Value |
| --- | --- |
| Root Directory | `what-to-eat-render-upload` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn webapp.app:app --host 0.0.0.0 --port $PORT --workers 1` |
| Health Check Path | `/api/health` |
| Secret Environment Variable | `QWEN_API_KEY` |

To preserve accounts and history, mount a persistent disk at `/var/data` and set `EAT_DB_PATH=/var/data/local.sqlite3`. Without persistent storage, data retention across deployments, rebuilds or restarts is not guaranteed.

The current version uses one instance and one worker. The default Render hostname is added to the host allowlist through `RENDER_EXTERNAL_HOSTNAME`. Custom domains require an allowlist update. Any additional reverse proxy must support SSE and disable response buffering.

Restart or redeploy after changing Python code; refreshing the page does not reload the backend. On its first start, the progress update adds a database field while retaining existing application tables. Jobs interrupted by a restart are marked for regeneration.

## Tests

Run the added progress tests from the application directory:

```powershell
.\.venv\Scripts\python.exe -m unittest test_live_progress -v
node test_live_progress_ui.js
```

The frontend tests require Node.js. API tests use temporary databases, a mock model and local HTTP connections, without calling a paid model API.

Coverage includes receiving progress before the model returns, displaying results after validation, hiding rejected drafts, personal job access, room sharing, access revocation after leaving, changed requirements, clock offsets of 40 seconds in either direction, and timer restoration. These tests verify workflows and defined rules, not model accuracy across all food scenarios.

## Limitations and Next Steps

- The catalogue is limited. There is no live restaurant, stock, price, opening-hours or ordering integration.
- Ingredient and dish reference data need expansion and verification. Calories and prices are estimates.
- Input currently combines forms with free-text notes. Full natural-language form filling with user confirmation is not implemented.
- Programmatic checks cannot guarantee that actual food is free of allergens or cross-contact.
- There is no record confirming what users actually ate. Recommendation history is not an actual meal log and cannot guarantee variety across meals.
- Higher concurrency and multiple instances require further changes to the SQLite and background-job design.

Future work includes better natural-language input, stronger data references, broader candidate coverage, improved group conflict handling and comparisons with asking the model directly.
