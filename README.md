# Antigravity To-Do List Application 🚀

A production-grade, feature-rich To-Do List management system built using **Streamlit**, **Python**, and the **Antigravity** architecture design patterns. This application separates concern into strict modular layers (Service Layer, Repository Pattern, Atomic JSON Storage, and NLP Task Agents).

---

## Features

1. **📊 Analytical Dashboard:**
   - Real-time metric cards (Total tasks, Pending status counts, Completed task, Due today indicator, Completion rate progress bar).
   - Visual charts (Plotly Pie chart for categories and Bar chart for priority distributions).
   - Scrollable recent activity feed showing auditing actions.

2. **➕ Task Creation:**
   - Validation against empty text input, duplicates (title and due date), and invalid priorities/categories/statuses.
   - Prevention of setting due dates in the past.
   - Comma-separated tag parsing and toggle switches for alerts.
   - **🤖 Antigravity AI Agent:** Natural language processing parsing (e.g., "add buy milk tomorrow priority high category shopping").

3. **📋 Tasks Directory (Interactive List):**
   - Live query searching, sorting (due date, priority, title, created date).
   - Category and priority dropdown filters.
   - Status tab separation (All, Pending, In Progress, Completed).
   - Inline task details modification (Edit Form) and task deletion.
   - Checkboxes supporting **Bulk Complete** and **Bulk Delete**.
   - Built-in UI pagination limiting visible rows per page.

4. **📜 Activity Audit Logs (History):**
   - Chronological logging of all CRUD actions, imports, restores, and backups.
   - State difference visual viewer (Old state vs. New state JSON representation).
   - Filter by specific actions, text search, and chronological sorting.
   - Action buttons to **Export CSV** audits and **Clear logs**.

5. **⚙️ Settings & System Control:**
   - Light Mode vs. Dark Mode theme toggle.
   - Instant database snapshot **Backup** creation and **Restore** recovery options.
   - Single-file JSON database download **Export** and upload **Import**.
   - High-alert Factory Reset buttons to purge tasks or logs.

---

## Project Structure

```text
todo_antigravity/
│
├── app.py                      # Main router & session state initialization
├── requirements.txt            # Project library dependencies
├── README.md                   # Setup and system layout guide
├── config.py                   # Dir configuration, path resolver, state presets
├── constants.py                # Priorities, categories, statuses, colors mappings
├── logger.py                   # Central Loguru handler writing to logs/app.log
│
├── data/
│   ├── tasks.json              # Tasks JSON database storage
│   └── history.json            # Audit history logs database
│
├── models/
│   └── task_model.py           # Domain models for Task and HistoryItem (Pydantic v2)
│
├── repository/
│   └── task_repository.py      # CRUD database operations (Repository pattern)
│
├── services/
│   └── task_service.py         # Business operations layer (Service pattern)
│
├── pages/                      # Multi-page Streamlit dashboards
│   ├── Dashboard.py            # Main analytical metrics and charts
│   ├── Add_Task.py             # Form creation + AI NLP command input
│   ├── Task_List.py            # Tasks list directories (search, edit, sort, bulk)
│   ├── History.py              # Activity logger table & JSON diff viewer
│   └── Settings.py             # Themes, backups, exports & factory resets
│
├── utils/
│   ├── storage.py              # Atomic JSON reads/writes & copy file backups
│   ├── validators.py           # Integrity inputs validation (past date, duplicate)
│   ├── helpers.py              # Badge HTML generators & CSS loaders
│   └── history_manager.py      # History logging caller & CSV exporter
│
├── assets/
│   └── style.css               # Premium CSS glassmorphism, metrics, badges styles
│
└── antigravity/
    ├── retrieval.py            # Keyword searches & TF-IDF semantic rankings
    ├── task_agent.py           # NL command parser
    ├── workflow.py             # Pipeline orchestrator
    └── memory.py               # Session chat logs buffer memory
```

---

## Installation & Setup

Ensure you have Python 3.8+ installed on your computer.

1. Clone or download this project workspace repository into your local machine:
   ```bash
   cd c:\Users\svcs\Desktop\todolist
   ```

2. Install all required dependencies using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

3. Launch the Streamlit application:
   ```bash
   streamlit run app.py
   ```

4. The application should launch immediately in your default browser at `http://localhost:8501`.

---

## Future Enhancements

- **Relational Databases Support:** Migrate storage from JSON file layouts to SQLite or PostgreSQL using SQLAlchemy repos.
- **AI Agent Integration:** Connect `task_agent.py` to OpenAI GPT or Google Gemini API models for genuine natural language reasoning instead of regex rules.
- **Sub-tasks and Checklists:** Allow nesting sub-items inside tasks.
- **User Authentication:** Support Google OAuth2 or AWS Cognito accounts separating task domains per user.
