# Demo Walkthrough

This document reproduces the trainer's 2-hour classroom demonstration in a form you can follow after class.

> The Bitbucket and Splunk portions mirror the themes of the WA3525 course material.  
> SonarQube is supplemental content added to demonstrate static code analysis and a Quality Gate in the delivery workflow.

---

# Demo goals

By the end of this walkthrough you should be able to explain this flow:

```text
Developer
   |
   v
Bitbucket
   |
   v
Pipeline
   |
   v
SonarQube
   |
   v
Application
   |
   v
Splunk
```

And answer:

```text
Bitbucket    -> What changed?
Pipeline     -> Can we build/test it?
SonarQube    -> Should the code proceed?
Splunk       -> What is happening while it runs?
```

---

# Part 1 — Start the sample application

## Step 1. Clone the repository

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd bitbucket-sonarqube-splunk-demo
```

## Step 2. Create an environment

```bash
python -m venv .venv
```

Activate it.

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

## Step 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Step 4. Run tests

```bash
pytest
```

Expected:

```text
1 passed
```

## Step 5. Start the service

```bash
python app.py
```

Expected:

```text
Running on http://127.0.0.1:5000
```

## Step 6. Generate application activity

In another terminal:

```bash
curl http://localhost:5000/
```

Expected JSON:

```json
{
  "service": "order-service",
  "status": "running"
}
```

Successful order:

```bash
curl http://localhost:5000/order/1001
```

Simulated failure:

```bash
curl http://localhost:5000/payment/1001
```

The payment endpoint returns HTTP 500 intentionally.

Check:

```text
logs/application.log
```

---

# Part 2 — Bitbucket repository workflow

## Goal

Practice:

```text
branch -> change -> commit -> push -> pull request
```

## Step 1. Create a feature branch

```bash
git checkout -b feature/payment-api
```

Check:

```bash
git branch
```

Expected:

```text
* feature/payment-api
  main
```

## Step 2. Change the application

For example, change the payment error response in `app.py`:

From:

```python
"status": "payment_failed"
```

To:

```python
"status": "payment_timeout"
```

## Step 3. Review before committing

```bash
git status
git diff
```

This is a useful habit before every commit.

## Step 4. Commit

```bash
git add app.py
git commit -m "Improve payment timeout response"
```

Inspect history:

```bash
git log --oneline -5
```

## Step 5. Push

If your remote repository is Bitbucket:

```bash
git push -u origin feature/payment-api
```

## Step 6. Create a Pull Request

In Bitbucket:

```text
Source branch:       feature/payment-api
Destination branch:  main
```

Review:

- commit
- changed file
- diff
- reviewer
- comments
- approvals
- pipeline status

### Review question

Why is this safer than changing `main` directly?

Suggested answer:

> The feature branch isolates the change and the pull request creates a controlled review point before the code is merged.

---

# Part 3 — Bitbucket Pipelines

Open:

```text
bitbucket-pipelines.yml
```

The starter pipeline contains:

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

Read it as:

```text
Use Python container
        |
        v
Install dependencies
        |
        v
Run pytest
        |
        v
PASS / FAIL
```

## Trigger the pipeline

Make a harmless update to `README.md`, then:

```bash
git add .
git commit -m "Trigger pipeline review"
git push
```

Open Bitbucket -> **Pipelines**.

Inspect:

- pipeline trigger
- step
- logs
- exit status
- overall result

---

# Part 4 — Deliberately fail CI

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

Commit:

```bash
git add tests/test_app.py
git commit -m "Demo failing test"
git push
```

Expected:

```text
pytest -> FAILED
pipeline -> FAILED
```

### Think about it

The code was successfully pushed to Git.

But the pipeline tells us:

```text
Git operation succeeded
Software validation failed
```

This distinction is important.

## Repair the test

Restore:

```python
assert response.status_code == 200
```

Commit and push.

```bash
git add tests/test_app.py
git commit -m "Fix failing test"
git push
```

Expected:

```text
PIPELINE PASSED
```

---

# Part 5 — Secured repository variables

A common next step is authenticating to another system, such as:

- Docker Hub
- SonarQube
- cloud service
- deployment platform

Never do this:

```yaml
- docker login -u student -p RealPassword
```

Instead create variables in Bitbucket repository settings, for example:

```text
DOCKER_USERNAME
DOCKER_PASSWORD
SONAR_TOKEN
```

Mark secret values as secured.

Reference them:

```yaml
- echo "$DOCKER_PASSWORD" | docker login -u "$DOCKER_USERNAME" --password-stdin
```

### Security review

A Git repository preserves history.

Deleting a secret from the newest version does not necessarily remove it from history.

If a real secret is ever committed:

1. revoke or rotate it immediately
2. remove it from current code
3. follow your organization's process for cleaning repository history

---

# Part 6 — Docker review

The included Dockerfile is:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

Build:

```bash
docker build -t order-service:demo .
```

Run:

```bash
docker run --rm -p 5000:5000 order-service:demo
```

Test:

```bash
curl http://localhost:5000/
```

Stop the container when finished.

---

# Part 7 — SonarQube review

## Why add SonarQube?

A passing functional test answers:

```text
"Did this tested behavior work?"
```

Static analysis asks different questions:

```text
"Are there code-quality, maintainability, or security concerns?"
```

## Starter configuration

Open:

```text
sonar-project.properties
```

Update the placeholder values for your environment.

Typical local SonarQube analysis uses a scanner command similar to:

```bash
sonar-scanner \
  -Dsonar.host.url=<YOUR-SONARQUBE-URL> \
  -Dsonar.token="$SONAR_TOKEN"
```

The exact command depends on how your instructor or organization configured SonarQube.

## Things to inspect in SonarQube

Focus on:

```text
Reliability
Security
Maintainability
Coverage
Duplications
Security Hotspots
Quality Gate
```

## Quality Gate mental model

```text
Analyze
  |
  v
Quality Gate
 /         \
FAIL       PASS
 |           |
STOP       CONTINUE
```

## Suggested practice issue

Temporarily add a deliberately poor code example to a local practice branch, such as an unused credential-like constant:

```python
demo_password = "admin123"
```

Do **not** use a real credential.

Run the scanner and inspect whether your Sonar rules detect a relevant issue.

Then remove the line, re-run analysis, and compare the result.

> Do not depend on one specific issue type appearing in every SonarQube environment. Rules and Quality Profiles vary by organization and version.

---

# Part 8 — Optional pipeline + SonarQube concept

A more complete delivery flow is:

```text
Install
  |
  v
Test
  |
  v
Sonar Scan
  |
  v
Quality Gate
 /       \
FAIL     PASS
 |         |
STOP      BUILD
```

A conceptual pipeline step may look like:

```yaml
- step:
    name: SonarQube Analysis
    script:
      - sonar-scanner
```

You will normally also need:

```text
SONAR_HOST_URL
SONAR_TOKEN
```

as secured variables.

The exact integration varies by SonarQube deployment, scanner, and organization policy.

---

# Part 9 — Splunk review

The course lab focuses on accessing Splunk, searching data, and creating/managing dashboards.

Use:

```text
logs/application.log
```

as review data.

## Step 1. Ingest the file

Use the Splunk environment provided by your instructor or organization.

Place the data in the index used for your exercise.

The searches below assume:

```text
index=main
```

Change it if your environment uses a different index.

---

# Part 10 — Basic SPL searches

## Search all indexed data

```spl
index=main
```

Question:

> What events are present?

## Search only ERROR events

```spl
index=main ERROR
```

Question:

> How many error events are present?

## Search payment errors

```spl
index=main ERROR service=payment
```

Question:

> Are payment failures more common than other service failures?

---

# Part 11 — Aggregation

Run:

```spl
index=main ERROR
| stats count by service
```

Read the search in two stages:

```text
index=main ERROR
       |
       v
Find matching events

| stats count by service
       |
       v
Group them by service and count
```

Expected from the provided sample data:

```text
service       count
payment          3
inventory        1
```

---

# Part 12 — Time analysis

Run:

```spl
index=main ERROR
| timechart count
```

Switch to an appropriate visualization.

Question:

> Are the errors isolated or clustered in time?

---

# Part 13 — Build a dashboard

Save useful searches as panels.

Suggested dashboard name:

```text
Order Service Operations
```

Suggested panels:

```text
1. Total Errors
2. Errors by Service
3. Errors Over Time
```

The goal of the dashboard is to make repeated operational questions visible without rebuilding every search manually.

---

# Part 14 — End-to-end incident scenario

Imagine users report:

> "Orders work, but payments are timing out."

Work through the tool chain.

## Bitbucket

Ask:

```text
What changed recently?
```

Look at:

- commits
- branches
- pull requests

## Pipeline

Ask:

```text
Did the automated checks pass?
```

Look at:

- test execution
- failures
- build logs

## SonarQube

Ask:

```text
Did the change meet our code-quality policy?
```

Look at:

- issues
- quality gate
- new-code findings

## Splunk

Ask:

```text
What is actually happening while the service runs?
```

Search:

```spl
index=main ERROR service=payment
```

Then:

```spl
index=main ERROR service=payment
| stats count by error
```

The important lesson is that these tools answer different questions.

---

# Part 15 — Review challenge

Without looking back, complete this table:

| Question | Tool / feature |
|---|---|
| What changed? | |
| Who reviewed it? | |
| Did automated tests pass? | |
| Did code meet quality policy? | |
| What errors are happening in the running service? | |
| How can we summarize errors by service? | |

Answers:

| Question | Tool / feature |
|---|---|
| What changed? | Bitbucket commits / diff |
| Who reviewed it? | Bitbucket Pull Request |
| Did automated tests pass? | Bitbucket Pipelines |
| Did code meet quality policy? | SonarQube Quality Gate |
| What errors are happening in the running service? | Splunk |
| How can we summarize errors by service? | SPL `stats` |

---

# Part 16 — Suggested after-class challenge

Try extending the repository.

## Challenge A — Add a new endpoint

Add:

```text
/inventory/<item_id>
```

Generate INFO and ERROR log events.

## Challenge B — Add a test

Write a pytest test for the new endpoint.

## Challenge C — Break the pipeline

Intentionally make the test fail.

Observe:

```text
commit -> push -> pipeline failure
```

Then fix it.

## Challenge D — Run SonarQube

Analyze your new code and inspect the new-code results.

## Challenge E — Extend Splunk

Search for inventory errors:

```spl
index=main ERROR service=inventory
```

Create a dashboard panel showing failures by service.

---

# Final memory aid

```text
BITBUCKET
Source + collaboration

PIPELINES
Automation

SONARQUBE
Code quality

SPLUNK
Operational visibility
```

Or:

```text
Change
  |
  v
Validate
  |
  v
Evaluate
  |
  v
Observe
```
