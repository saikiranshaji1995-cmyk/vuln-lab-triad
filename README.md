# Vuln Lab Triad (XSS + SQLi + IDOR)

Vuln Lab Triad is an intentionally vulnerable training lab built with **Flask + SQLite + Docker**.

It helps demonstrate that you can:

1. Build vulnerable systems for red-team style testing
2. Reproduce and exploit real classes of web vulnerabilities
3. Explain exactly how to fix those flaws in production code

## Included Vulnerabilities

- **SQL Injection (SQLi)**:
  - Vulnerable login query in `/login`
  - Vulnerable user search query in `/search-users`
- **Stored Cross-Site Scripting (XSS)**:
  - Unsanitized comment rendering in `/comments`
- **IDOR (Broken Object-Level Authorization)**:
  - `/api/orders/<order_id>?user_id=<id>` trusts user-controlled `user_id`

## Repository Structure

```text
vuln-lab-triad/
├── app.py
├── init_db.py
├── templates/
├── static/
├── exploits/
│   ├── exploit_sqli.py
│   ├── exploit_xss.py
│   └── exploit_idor.py
├── database/
│   └── .gitkeep
├── payloads/
│   ├── idor_targets.txt
│   ├── sqli_payloads.txt
│   └── xss_payloads.txt
├── examples/
│   ├── run_lab.txt
│   ├── run_exploits.txt
│   └── sample_exploit_output.txt
├── screenshots/
│   └── README.md
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Quick Start (Local)

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows PowerShell
pip install -r requirements.txt
python init_db.py
python app.py
```

Open:

- `http://127.0.0.1:5000`

Default lab users:

- `alice / alice123`
- `bob / bob123`
- `admin / admin123`

## Quick Start (Docker)

```bash
docker compose up --build
```

The lab binds to loopback by default and uses a per-process random session secret unless `APP_SECRET_KEY` is set. Keep it on a trusted local network; the vulnerabilities below are intentional training exercises.

## Exploit Demonstrations

Run against local lab instance only:

```bash
python exploits/exploit_sqli.py --base-url http://127.0.0.1:5000
python exploits/exploit_xss.py --base-url http://127.0.0.1:5000
python exploits/exploit_idor.py --base-url http://127.0.0.1:5000
```

## Vulnerability Breakdown

### 1) SQL Injection

- Root cause: user input concatenated directly into SQL strings.
- Impact:
  - Login bypass
  - Data exposure in search endpoint
- Fix:
  - Use parameterized SQL everywhere
  - Add server-side input validation
  - Remove SQL debug leakage

### 2) Stored XSS

- Root cause: user content rendered with `|safe`.
- Impact:
  - Script execution in victims' browsers
  - Session theft / malicious actions as victim
- Fix:
  - Remove unsafe rendering
  - Escape user input by default
  - Add CSP and output encoding controls

### 3) IDOR

- Root cause: endpoint authorizes on user-controlled `user_id`.
- Impact:
  - Cross-account order access
  - Sensitive data leakage
- Fix:
  - Enforce ownership from authenticated session, not request params
  - Apply object-level authorization checks per record

## Suggested Recruiter Demo Flow

1. Run lab in Docker
2. Show vulnerable code path in `app.py`
3. Execute each exploit script
4. Show leaked/unsafe output
5. Explain patch strategy and secure coding changes

## Git URL

`https://github.com/saikiranshaji1995-cmyk/vuln-lab-triad.git`

## Suggested GitHub Description

`Intentionally vulnerable Flask + SQLite lab with XSS, SQLi, and IDOR plus exploit scripts for authorized security training.`

## Suggested GitHub Topics

- `cybersecurity`
- `pentesting`
- `flask`
- `sqlite`
- `xss`
- `sqli`
- `idor`
- `security-lab`
- `docker`

## Ethical and Legal Notice

This lab is for **education and authorized testing only**.  
Do not deploy exposed vulnerable code to public infrastructure.  
Do not run exploits against systems you do not own or explicitly have permission to test.

