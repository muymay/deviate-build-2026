# Main Street Scout

A one-page brief that helps Chicago small business owners compete locally. An owner enters a business name, a type of business, a neighborhood, and whether the business is already open or still being planned. In about 40 seconds, Main Street Scout searches the live web and returns a brief with every claim linked to its public source.

Built for the "Main Street" hackathon theme: help local businesses compete locally.

## What the brief covers

1. **Knowing the local market.** Nearby competitors, what customers praise, what they complain about, and the gap a new or existing business could fill.
2. **Finding customers.** Upcoming neighborhood events, openings and news to ride, plus the chambers, associations and markets where owners can reach customers.
3. **Money on the table.** City of Chicago, Cook County and State of Illinois grants, loans and programs, with who qualifies and the deadline when the source lists one.
4. **Staying compliant.** Licenses, permits, inspections, renewals and filing deadlines, with the office that handles each. For businesses still being planned, this becomes "Opening and staying compliant" and lists the steps in the order to tackle them.
5. **Three actions for this week.** Each action names the finding it comes from and carries that finding's source link.

The brief downloads as a Markdown file (plain text with simple formatting that opens in any text editor).

## How it works

1. The owner fills in the form.
2. For each of the four research sections, the app runs two targeted web searches through Tavily, a search service built for AI tools. Searches for programs and rules favor official government sites (chicago.gov, cookcountyil.gov, illinois.gov, sba.gov).
3. Claude (model `claude-sonnet-5-5`) writes each section using only the search results it was given, and cites a link after every claim. It is told to leave out anything the sources do not support.
4. The four sections run at the same time. A final Claude call turns them into three actions for this week.
5. If one section fails, the rest of the brief still appears, with a short notice in the failed section.

## Files

| File | Purpose |
|---|---|
| `app.py` | The web page: the form, loading messages, the brief, and the Download button (built with Streamlit) |
| `scout.py` | The engine: searches, Claude calls, and the downloadable version of the brief |
| `requirements.txt` | The four Python packages the app needs |
| `.env` | Private settings: the Tavily key. Kept out of the project's saved history. |
| `.env.example` | A blank copy of `.env` showing which settings are expected |

## Run it

These commands go in the Terminal app, from inside the project folder.

One-time setup creates a private Python environment for this project and installs its packages:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Next, copy `.env.example` to `.env` and paste your Tavily key after `TAVILY_API_KEY=`. Claude signs in through your Anthropic Console login. To use an Anthropic API key instead, paste it after `ANTHROPIC_API_KEY=`.

Then start the app, which opens at http://localhost:8501:

```bash
.venv/bin/streamlit run app.py
```

## Limits

- The brief is only as good as what the live search finds that day. Verify key facts, especially deadlines and amounts, before acting.
- It is general guidance, not legal, tax or financial advice.
- It uses public web data only. It stores nothing about the businesses that are searched.
- Each brief costs a few cents in search and Claude usage.
