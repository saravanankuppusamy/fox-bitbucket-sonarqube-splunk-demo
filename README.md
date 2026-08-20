# Bitbucket, SonarQube, and Splunk — Demo Review Repository

This repository is a **post-class review bundle** for the one-day Bitbucket / SonarQube / Splunk training.

It gives you a small sample application and a repeatable walkthrough showing how these tools fit together in a DevOps workflow:

```text
Developer
   |
   | Git push
   v
Bitbucket
Repository -> Branch -> Commit -> Pull Request
   |
   v
Bitbucket Pipelines
Build -> Test -> Quality Check
   |
   v
SonarQube
Analyze -> Issues -> Quality Gate
   |
   | PASS
   v
Application / Container
   |
   | application logs
   v
Splunk
Search -> Analyze -> Visualize -> Dashboard
```

## What this repository is for

Use this repository after class to review:

- Bitbucket repository and branching workflow
- commits and pull requests
- Bitbucket Pipelines
- repository variables / secrets
- automated testing
- SonarQube static analysis and Quality Gates
- application logging
- Splunk searches using SPL
- Splunk visualizations and dashboards

> **Course note**
>
> The supplied WA3525 lesson and lab guides cover Bitbucket, Bitbucket Pipelines, and Splunk.  
> The SonarQube section in this repository is supplemental material added to demonstrate how code quality checks can be placed into a CI/CD workflow.

---

## Repository contents

```text
.
├── README.md
├── demo.md
├── app.py
├── requirements.txt
├── Dockerfile
├── bitbucket-pipelines.yml
├── sonar-project.properties
├── .gitignore
├── tests/
│   └── test_app.py
└── logs/
    └── application.log
```

## Sample application

The repository contains a deliberately small Flask service called **order-service**.

Endpoints:

| Endpoint | Purpose |
|---|---|
| `/` | Health/status response |
| `/order/<order_id>` | Simulates successful order lookup |
| `/payment/<order_id>` | Simulates a payment timeout and writes an ERROR log |

The application is intentionally simple because the focus of the exercise is the delivery pipeline and observability workflow rather than application development.

---

# 1. Prerequisites

For local review you should have:

- Git
- Python 3.10+
- `pip`
- Docker, if you want to build the container locally
- access to a Bitbucket workspace for pipeline practice
- access to a SonarQube or SonarCloud project if you want to run static analysis
- access to Splunk if you want to reproduce the log-search exercise

Check your tools:

```bash
git --version
python --version
pip --version
docker --version
```

---

# 2. Run the application locally

Clone this repository from GitHub:

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd bitbucket-sonarqube-splunk-demo
```

Create a virtual environment:

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
```

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
pytest
```

Start the service:

```bash
python app.py
```

Open another terminal and try:

```bash
curl http://localhost:5000/
curl http://localhost:5000/order/1001
curl http://localhost:5000/payment/1001
```

The payment request intentionally returns an error so that the application produces useful log events for the Splunk exercise.

---

# 3. Review the Git / Bitbucket workflow

The main concepts to review are:

```text
main
 |
 +---- feature/payment-api
          |
          +-- changes
          +-- commit
          +-- push
          +-- pull request
          +-- review
          +-- merge
```

Create a branch:

```bash
git checkout -b feature/payment-api
```

Make a small change to `app.py`.

Inspect the change:

```bash
git status
git diff
```

Commit:

```bash
git add .
git commit -m "Update payment API"
```

Push:

```bash
git push -u origin feature/payment-api
```

In Bitbucket, create a Pull Request from:

```text
feature/payment-api -> main
```

Review:

- changed files
- comments
- reviewers
- approvals
- pipeline result
- merge status

## Why branches and pull requests matter

Branches allow work to be isolated from the stable branch.

Pull requests give a team a structured point for:

- review
- discussion
- automated checks
- approvals
- merge decisions

---

# 4. Review Bitbucket Pipelines

The included `bitbucket-pipelines.yml` demonstrates a simple CI flow:

```text
Git Push
   |
   v
Bitbucket Pipeline
   |
   +-- Install dependencies
   |
   +-- Run tests
   |
   +-- Optional Sonar analysis
```

The core test pipeline is:

```yaml
image: python:3.11

pipelines:
  default:
    - step:
        name: Install and Test
        caches:
          - pip
        script:
          - pip install -r requirements.txt
          - pytest
```

A pipeline is useful because the build/test instructions are stored with the code instead of being remembered and executed manually.

## Deliberately break a test

Open:

```text
tests/test_app.py
```

Change:

```python
assert response.status_code == 200
```

to:

```python
assert response.status_code == 201
```

Commit and push.

Expected result:

```text
INSTALL      PASS
TEST         FAIL
PIPELINE     FAILED
```

Fix the assertion and push again.

Expected result:

```text
PIPELINE     PASSED
```

A failed pipeline is useful when it prevents an incorrect change from progressing.

---

# 5. Repository variables and secrets

Do not store secrets directly in source code or pipeline YAML.

Bad:

```yaml
- docker login -u student -p MyPassword123
```

Preferred approach:

```text
Bitbucket Repository Variables
        |
        +-- DOCKER_USERNAME
        +-- DOCKER_PASSWORD (secured)
```

Then reference them at runtime:

```yaml
- echo "$DOCKER_PASSWORD" | docker login -u "$DOCKER_USERNAME" --password-stdin
```

Typical values that should be stored as secured variables include:

- Docker registry password/token
- Sonar token
- cloud credentials
- API keys

Never commit real secrets into a Git repository.

---

# 6. Review SonarQube

SonarQube is used here as a supplemental quality layer.

A useful mental model is:

```text
Tests
 |
 +-- Does the application behave as expected?

SonarQube
 |
 +-- What is the quality/security condition of the source?
```

Common categories you may see:

- Reliability
- Security
- Maintainability
- Coverage
- Duplications
- Security Hotspots
- Quality Gate

## Quality Gate

The important CI/CD concept is:

```text
Source
  |
  v
Sonar Analysis
  |
  v
Quality Gate
 /        \
FAIL      PASS
 |          |
STOP      CONTINUE
```

The goal is not simply to create another report. The goal is to use the report to influence a delivery decision.

The included `sonar-project.properties` is a starter configuration. You must adjust the project key and server settings for your own SonarQube environment.

---

# 7. Review Splunk

The sample application log is in:

```text
logs/application.log
```

Example events:

```text
2026-08-11 10:01:10 INFO user=john action=login status=success
2026-08-11 10:03:02 ERROR order=1001 service=payment error=timeout
2026-08-11 10:05:11 ERROR order=1004 service=inventory error=unavailable
```

After ingesting the file into Splunk, work through the following searches.

## All events

```spl
index=main
```

## Error events

```spl
index=main ERROR
```

## Payment errors

```spl
index=main ERROR service=payment
```

## Error count by service

```spl
index=main ERROR
| stats count by service
```

Conceptual result:

```text
service       count
-------------------
payment          3
inventory        1
```

## Errors over time

```spl
index=main ERROR
| timechart count
```

Save useful searches as dashboard panels.

Suggested dashboard:

```text
+--------------------------------------+
|       ORDER SERVICE OPERATIONS       |
+------------------+-------------------+
| Total Errors     | Errors by Service |
|       4          | payment      3    |
|                  | inventory    1    |
+------------------+-------------------+
|                                      |
|          Errors Over Time            |
|                                      |
+--------------------------------------+
```

---

# 8. End-to-end review questions

Try answering these without looking at the answers.

1. Where do we isolate work for a new feature?
2. Where do team members discuss and approve a proposed code change?
3. What file normally defines a Bitbucket Pipeline?
4. Where should passwords and access tokens be stored?
5. What is the purpose of an automated pipeline test?
6. What is the role of a SonarQube Quality Gate?
7. Which tool in this exercise is used to investigate application logs?
8. What does the SPL `stats` command help you do?
9. Why would you save a Splunk search to a dashboard?
10. Why is a failed CI pipeline sometimes a successful outcome?

## Answers

1. A Git branch.
2. A Pull Request.
3. `bitbucket-pipelines.yml`.
4. In a secured secret/variable store, such as Bitbucket secured repository variables.
5. To automatically verify a change before it progresses.
6. To decide whether analyzed code meets defined quality conditions.
7. Splunk.
8. Aggregate and summarize events.
9. To make recurring operational information easier to monitor and share.
10. Because it may have caught a bad change before deployment.

---

# 9. Suggested self-study sequence

For a 60–90 minute after-class review:

```text
10 min  Run application and tests
15 min  Practice Git branch/commit workflow
15 min  Review Bitbucket pipeline YAML
15 min  Review SonarQube concepts
20 min  Reproduce Splunk searches
10 min  Answer review questions
```

For the complete instructor-style walkthrough, see:

**[demo.md](demo.md)**

---

# 10. Important cleanup and security reminders

If you used personal cloud accounts during practice:

- remove unnecessary access tokens
- delete unused repository variables
- delete temporary Docker registry tokens
- remove test repositories if no longer needed
- never publish credentials in GitHub
- rotate any credential accidentally committed to Git

---

## Course workflow to remember

```text
Bitbucket
"What changed?"

Bitbucket Pipelines
"Can we build and test it?"

SonarQube
"Should this code proceed?"

Splunk
"What is happening while it runs?"
```
