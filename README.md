# Plotmark

Plotmark is a Django full-stack app for community garden plots with a LangChain tool-calling agent. Track allotments, plantings, and care notes, then ask the agent for a plot brief that reads and updates the same SQLite data.

## Stack

- Python 3.10+
- Django 5.2
- SQLite
- LangChain / LangGraph OpenAI agent
- Django templates + forms
- pytest-django

## Features

- Plot board with status: `fallow` → `prep` → `planted` → `harvest`
- Plantings with crop, variety, and status: `seeded` → `growing` → `ready` → `harvested`
- Care notes with `info` / `caution` severity
- LangChain agent tools over Django ORM (list/create plots, plantings, notes, briefs)
- Agent chat page with session history
- Django admin for plots, plantings, and notes
- Seeded demo plots via management command

## Architecture

```
Browser
  │
  ├── Django views / templates  (plots, plantings, notes)
  └── Agent chat view
          │
          ▼
    LangChain create_agent
          │
          ├── list/get/create plots
          ├── list/add plantings
          ├── mark ready / harvested
          ├── list/add care notes
          └── brief_plot
                │
                ▼
           Django ORM (SQLite)
```

## Project layout

```
plotmark/
├── config/
├── garden/
│   ├── agent/
│   ├── management/commands/
│   ├── models.py
│   ├── views.py
│   └── tests.py
├── templates/
├── static/css/
├── manage.py
├── requirements.txt
├── .env.example
├── LICENSE
└── README.md
```

## Setup

```bash
git clone https://github.com/<your-username>/plotmark.git
cd plotmark

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # macOS/Linux: cp .env.example .env
# set OPENAI_API_KEY in .env for the agent page

python manage.py migrate
python manage.py seed_plots
```

## Run

```bash
python manage.py runserver
```

- Board: http://127.0.0.1:8000/
- Agent: http://127.0.0.1:8000/agent/
- Admin: http://127.0.0.1:8000/admin/

Optional:

```bash
python manage.py createsuperuser
```

## Agent prompts to try

- What plots are planted?
- Brief A12 and list ready plantings
- Add kale to plot B04 planted today
- Mark the tomato planting on A12 ready

## Tests

Tool and view tests do not need an API key:

```bash
pytest
```

## License

MIT
