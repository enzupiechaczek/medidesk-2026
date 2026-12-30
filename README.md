# MediDesk 2026

**AI-powered patient-support ticket triage on AWS.** A patient types a message; the system
classifies it into one of six categories, flags anything that needs a human, stores the ticket,
and lets staff list and update tickets. Built during the EARTech IT AI & Cybersecurity Winter
Bootcamp 2026.

---

## What it does

1. A patient submits a free-text message from the web page.
2. `createTicket` runs a small text classifier and returns a **category**, a **confidence**, a
   **priority** (urgent / normal) and a **needsReview** flag, then stores the ticket in DynamoDB.
3. Staff open the page to **list** tickets (`getTickets`) and **update** their status
   (`updateTicket`).

**Categories:** `appointment`, `billing`, `general`, `lab_results`, `prescription`, `symptoms`.

**Safety flag:** a ticket is marked `needsReview = true` when
`confidence < 0.5` **OR** `category == "symptoms"` **OR** `priority == "urgent"`, so critical
messages always reach a human regardless of model confidence.

---

## Architecture

```mermaid
flowchart LR
    U[Patient / Staff browser] -->|static site| S3[(S3 - frontend)]
    U -->|HTTPS JSON| AGW[API Gateway]
    AGW -->|POST /tickets| L1[Lambda createTicket]
    AGW -->|GET /tickets| L2[Lambda getTickets]
    AGW -->|PATCH /tickets/id| L3[Lambda updateTicket]
    L1 --> DDB[(DynamoDB - MediDeskTable)]
    L2 --> DDB
    L3 --> DDB
    L1 -. logs/metrics .-> CW[CloudWatch]
    L2 -. logs/metrics .-> CW
    L3 -. logs/metrics .-> CW
    GH[GitHub Actions] -->|OIDC role, on push to main| L1
    GH --> L2
    GH --> L3
    GH -->|s3 sync| S3
```

An editable version is in [`docs/architecture.drawio`](docs/architecture.drawio).

- **Frontend** – a single static `index.html` served from an **S3** bucket; it calls the API.
- **API Gateway** – exposes `POST /tickets`, `GET /tickets`, `PATCH /tickets/{ticketId}`.
- **Three Lambda functions** – `createTicket` (classify + store), `getTickets` (list),
  `updateTicket` (change status).
- **DynamoDB** – table `MediDeskTable`, keyed on `ticketId`.
- **CloudWatch** – logs and the Errors / 5xx dashboard widgets.
- **GitHub Actions + OIDC** – every push to `main` assumes an AWS role (no long-lived keys),
  updates the three functions and syncs the frontend to S3.

---

## Folder layout

```
backend/
  createTicket/     classify a message and store the ticket (triage.py + model.json)
  getTickets/       list tickets, newest first
  updateTicket/     change a ticket's status (new / in_progress / resolved)
frontend/           index.html (the patient/staff page)
ml/                 training, evaluation and export scripts
data/               synthetic training data (*.csv)
data_test/          held-out QA set (qa_test.csv)
postman/            MediDesk collection + Dev environment
docs/               reports, risk register, model card, this diagram
.github/workflows/  deploy.yml (CI/CD)
```

---

## The model

A scikit-learn pipeline: **TF-IDF** (lowercase, 1–2 grams, sublinear tf) + **LogisticRegression**
(`C=10`, `class_weight="balanced"`). Trained on everything under `data/*.csv`.

Because a Lambda cannot easily ship scikit-learn, the learned numbers (vocabulary, idf weights,
coefficients) are **exported to `model.json`** and a small pure-Python function
(`backend/createTicket/triage.py`) reproduces the prediction. The two must give identical answers.

### Train, evaluate, export

```bash
cd ml
pip install -r requirements.txt

python train.py            # trains on data/*.csv  ->  model.joblib
python evaluate_qa.py      # accuracy + report on data_test/qa_test.csv
python export_model.py     # model.joblib  ->  model.json  (copy into backend/createTicket/)
python parity_check.py     # confirms triage.py matches the scikit-learn model
```

> Do **not** add the QA test messages to the training data.

---

## Deploy

Deployment is automatic. On every push to `main`, `.github/workflows/deploy.yml`:

1. assumes the AWS role via **OIDC** (`AWS_ROLE_ARN`, region `us-east-1`);
2. zips and updates `medidesk-createTicket`, `medidesk-getTickets`, `medidesk-updateTicket`;
3. `aws s3 sync frontend s3://$S3_BUCKET --delete`.

The workflow runs only on `main`, matching the trust policy — pull-request branches cannot deploy.

---

## Testing

- **Postman** – `postman/MediDesk.postman_collection.json` with the *MediDesk Dev* environment.
- **Live regression** – `python ml/run_qa_against_api.py <INVOKE-URL>` scores the deployed API
  against `data_test/qa_test.csv`.
- **Results** – see [`docs/release-report.md`](docs/release-report.md).

---

## Known issues

- Overall QA accuracy sits around **83%**; six low-confidence categories are still confused
  (see the release report, bugs AB#3615–AB#3620).
- Two open UI bugs: AB#3614 (long messages overflow the card) and AB#3613 (a resolved ticket can
  be re-opened).

## Documentation

- [`docs/release-report.md`](docs/release-report.md) – final regression results
- [`docs/risk-register.md`](docs/risk-register.md) – risks and the red-flag safety review
- [`docs/model-card.md`](docs/model-card.md) – model card
- [`docs/test-plan.md`](docs/test-plan.md) – test plan
- [`docs/incident.md`](docs/incident.md) – the broke-it-on-purpose log
