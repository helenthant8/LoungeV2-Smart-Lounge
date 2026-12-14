# LoungeV2 — Smart Lounge Operations Platform

**An independent airport lounge operations prototype | Forward Deployed Engineer (FDE) portfolio project**

LoungeV2 explores how connected digital workflows can support the passenger experience and coordinate airport lounge operations across **Passengers, Reception, Food & Beverage (F&B), and Management**.

The project is inspired by real-world airport hospitality workflows and developed independently as a software engineering portfolio project.

> **Important disclaimer:** LoungeV2 is an independent educational prototype. It is not an official Emirates Group or Marhaba product, and it is not endorsed by or connected to either organisation. It does not connect to live Visa, Mastercard, or lounge-eligibility providers. Use fictional demonstration data only.

---

## Live demo and source code

- **Live application:** https://loungev2.streamlit.app
- **GitHub repository:** https://github.com/helenthant8/LoungeV2-Smart-Lounge
- **Local development address:** http://localhost:8502 (available only on the developer's computer while the local Streamlit server is running)

The live demo is a prototype. Its data storage and integrations should not be treated as a production service.

## The operational problem

Airport lounge teams coordinate multiple passenger-facing and back-of-house activities. Manual access checks, guest allowance checks, service requests, and limited operational visibility can create friction for both passengers and staff.

## Project approach

LoungeV2 models a connected lounge workflow with interfaces and operational views for different stakeholders:

- **Passengers:** access to a digital service experience and requests.
- **Reception:** access-verification recording, guest-session workflow, and table requests.
- **F&B and service teams:** a concept for coordinating passenger service requests.
- **Management:** operational visibility and analytics.

The exact capabilities available in the current prototype are described below; some broader workflows remain concepts or future development.

## Current prototype features

### Reception and access-verification workflow
- Record passenger access verification.
- Select a card programme for demonstration purposes.
- Use fictional benefit profiles to demonstrate guest-allowance checks.
- Record whether the check was performed externally by QR or manually by staff.
- Record staff confirmation and verification outcomes.
- Create an active guest session after a successful, staff-confirmed demonstration verification.

**Limitation:** The application does not independently validate card benefits or third-party QR codes. Staff must confirm eligibility through the authorised provider process outside this prototype before recording a result.

### Operational records and dashboard
- View recent verification records.
- Review verified and rejected outcomes where supported by the current implementation.
- Display operational metrics and analytics.
- View and coordinate table requests.

### Notifications
- Email notification integration using Gmail SMTP configuration.
- Keep credentials in local environment configuration or the hosting platform's secrets manager. Never commit credentials to the repository.

## Technology

| Area | Technology |
|---|---|
| Language | Python |
| User interface | Streamlit |
| Application logic | Python |
| Database | SQLite |
| QR utilities | qrcode and Pillow |
| Email notifications | SMTP / Gmail |
| Configuration | Environment variables |
| Version control | Git and GitHub |
| Hosting | Streamlit Community Cloud |

## Architecture overview

```text
Passenger / Reception / Operations
              |
              v
       Streamlit interfaces
              |
              v
       Python application
          /       \
         v         v
      SQLite    Email SMTP
      database  notifications
```

## Repository structure

```text
LoungeV2/
├── assets/                 # LoungeV2 visual assets
├── customer/               # Customer-facing interface modules
├── app.py                  # Application entry point / routing
├── auth.py                 # Authentication-related module
├── database.py             # Database connection and data operations
├── qr_service.py           # QR-related utilities
├── reception.py            # Reception dashboard
├── requirements.txt        # Python dependencies
├── .gitignore              # Excludes local secrets and database files
└── README.md
```

This is a high-level view; additional project files and folders may exist.

## Evidence and screenshots

Screenshots should be stored in the repository's `screenshots/` folder. Add only synthetic demonstration data and ensure screenshots do not expose personal information, credentials, or sensitive operational details.

Suggested evidence images:

| Evidence | Suggested file |
|---|---|
| Reception dashboard | `screenshots/reception-dashboard.png` |
| Access-verification form | `screenshots/access-verification.png` |
| Verification records | `screenshots/verification-records.png` |
| Analytics dashboard | `screenshots/analytics-dashboard.png` |
| Passenger portal | `screenshots/passenger-portal.png` |
| Table request workflow | `screenshots/table-requests.png` |

When the images are added, display them in this README using:

```markdown
![Reception dashboard](screenshots/reception-dashboard.png)
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/helenthant8/LoungeV2-Smart-Lounge.git
cd LoungeV2-Smart-Lounge
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure local secrets

Create a local `.env` file only if the application requires environment variables. Add the required values locally and do not commit this file. For a hosted deployment, configure secrets using the hosting provider's secrets settings.

Never put passwords, app passwords, API keys, or other credentials in source code, screenshots, or README examples.

### 5. Start the application

The reception dashboard can be started with:

```bash
python -m streamlit run reception.py
```

Open the local URL printed in the terminal. The port may differ if the default port is already in use.

## Security and data-handling notes

- Use fictional records for demonstrations.
- Do not enter full payment-card numbers, CVVs, PINs, passwords, or sensitive passenger data.
- Do not publish `.env`, database files (`*.db`, `*.sqlite`, `*.sqlite3`), or private configuration.
- The `.gitignore` file excludes common local secret and database files, but verify repository contents and commit history before sharing publicly.
- A local SQLite database is suitable for a learning prototype; it is not a substitute for a production database and deployment architecture.
- The prototype is not integrated with live payment-card eligibility or QR-validation services.

## Engineering skills demonstrated

- Translating operational observations into product requirements.
- Designing workflows for multiple stakeholder groups.
- Developing a Streamlit user interface.
- Implementing Python application and validation logic.
- Working with SQLite persistence and SQL queries.
- Integrating email notifications.
- Managing source control with Git and GitHub.
- Configuring and deploying a hosted prototype.
- Iteratively testing, debugging, and improving an application.
- Documenting system behaviour, limitations, and future work.

## Roadmap

- [x] Reception access-verification prototype
- [x] Guest allowance demonstration rules
- [x] Verification record workflow
- [x] Table request workflow
- [x] Analytics dashboard
- [x] Email notification integration
- [x] GitHub repository and hosted demo
- [ ] Add reviewed, privacy-safe screenshots as evidence
- [ ] Expand automated tests and validation
- [ ] Review persistent storage and deployment architecture
- [ ] Further develop passenger, F&B, and management workflows
- [ ] Evaluate AI-assisted operational features with human oversight

## Developer

**Helen Thant**

- **GitHub:** [@helenthant8](https://github.com/helenthant8)
- **Portfolio project:** [LoungeV2 — Smart Lounge Operations Platform](https://github.com/helenthant8/LoungeV2-Smart-Lounge)
- **Live demo:** https://loungev2.streamlit.app

---

LoungeV2 is part of my learning journey toward Forward Deployed Engineering, combining airport hospitality experience with software development, workflow analysis, and AI-assisted engineering.
