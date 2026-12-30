# MediDesk 2026

**AI-powered patient-support ticket triage on AWS.**

MediDesk allows patients to submit support messages through a web page. The system classifies each message into one of six categories, identifies tickets that require human review, stores them in DynamoDB, and allows staff to list and update ticket statuses.

Built during the EARTech IT AI & Cybersecurity Winter Bootcamp 2026.

---

## What It Does

1. A patient submits a free-text message through the web page.
2. The `createTicket` Lambda runs a text classifier and returns a **category**, **confidence score**, **priority** (`urgent` or `normal`), and a **needsReview** flag. It then stores the ticket in DynamoDB.
3. Staff can use the page to list tickets through `getTickets` and update their status through `updateTicket`.

**Categories:** `appointment`, `billing`, `general`, `lab_results`, `prescription`, `symptoms`.

**Safety flag:** A ticket is marked `needsReview = true` when `confidence < 0.5` OR `category == "symptoms"` OR `priority == "urgent"`. This ensures that critical messages are sent for human review regardless of model confidence.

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

An editable version of the architecture diagram is available at [`docs/architecture.drawio`](docs/architecture.drawio). An SVG version is also available at [`docs/architecture.svg`](docs/architecture.svg).

### Architecture components

- **Frontend:** A static `index.html` page hosted in an S3 bucket. It sends API requests to the backend.
- **API Gateway:** Exposes `POST /tickets`, `GET /tickets`, and `PATCH /tickets/{ticketId}`.
- **AWS Lambda:** Three functions handle ticket creation and classification, ticket listing, and ticket status updates.
- **DynamoDB:** Stores tickets in the `MediDeskTable`, using `ticketId` as the key.
- **CloudWatch:** Collects Lambda logs and provides monitoring, including Errors and 5xx dashboard widgets.
- **GitHub Actions and OIDC:** Automates deployment by assuming an AWS role without storing long-lived AWS access keys.

---

## Folder Layout

```text
backend/
  createTicket/       Classify messages and store tickets (triage.py + model.json)
  getTickets/         List tickets, newest first
  updateTicket/       Update ticket status (new / in_progress / resolved)

frontend/             index.html (patient and staff interface)
ml/                   Model training, evaluation, and export scripts
data/                 Synthetic training datasets (*.csv)
data_test/            Held-out QA dataset (qa_test.csv)
postman/              MediDesk Postman collection and Dev environment
docs/                 Reports, risk register, model card, and architecture diagrams
.github/workflows/    deploy.yml (CI/CD workflow)
```

---

## The Model

MediDesk uses a scikit-learn pipeline consisting of:

- **TF-IDF:** lowercase text, 1–2 grams, and sublinear term frequency.
- **Logistic Regression:** `C=10`, `max_iter=1000`, and `class_weight="balanced"`.

The model is trained using CSV datasets under `data/`.

Since deploying scikit-learn directly in a Lambda function is not practical for this project, the learned vocabulary, IDF weights, coefficients, and intercepts are exported to `model.json`.

The pure-Python implementation in `backend/createTicket/triage.py` uses this exported model to reproduce predictions without requiring scikit-learn in the Lambda runtime.

The exported implementation is checked against the original scikit-learn model using the parity-check script.

### Train, Evaluate, and Export

Run all commands from the **repository root** (the main project directory).

These steps require the ML scripts, training datasets, and QA test dataset from the corresponding ML tasks to be present in the repository.

Install the dependencies:

```bash
pip install -r ml/requirements.txt
```

Train the model:

```bash
python ml/train.py
```

Evaluate the model against the independent QA test set:

```bash
python ml/evaluate_qa.py
```

Export the trained model:

```bash
python ml/export_model.py
```

The training script reads CSV files from `data/` and creates `model.joblib` in the repository root.

The evaluation script uses `data_test/qa_test.csv` to measure model performance and report incorrect predictions.

The export script reads `model.joblib` and creates `model.json` in the repository root.

Copy the exported model into the Lambda directory:

```bash
# macOS / Linux / Git Bash
cp model.json backend/createTicket/model.json
```

```powershell
# Windows PowerShell
Copy-Item model.json backend/createTicket/model.json -Force
```

Finally, check prediction parity:

```bash
python ml/parity_check.py
```

The parity check verifies that `backend/createTicket/triage.py` produces the same predictions and sufficiently close confidence scores as the original scikit-learn model.

**Important:** Do not add the independent QA test messages to the training dataset.

---

## Deploy

Deployment is automated through GitHub Actions.

On every push to `main`, `.github/workflows/deploy.yml`:

1. Assumes the AWS deployment role through OIDC using `AWS_ROLE_ARN` in the `us-east-1` region.
2. Packages and updates the following Lambda functions:
   - `medidesk-createTicket`
   - `medidesk-getTickets`
   - `medidesk-updateTicket`
3. Synchronizes the frontend files to the S3 bucket using `aws s3 sync`.

The workflow runs only on `main`, matching the configured AWS OIDC trust policy. Pull-request branches cannot deploy through this workflow.

---

## Testing

The project can be tested using the following methods:

- **Postman:** Use `postman/MediDesk.postman_collection.json` with the `MediDesk Dev` environment to test the API endpoints.
- **Live API regression:** Run `python ml/run_qa_against_api.py <INVOKE-URL>` to evaluate the deployed API against `data_test/qa_test.csv`. This requires the corresponding QA script and dataset to be present.
- **Model parity:** Run `python ml/parity_check.py` after training, exporting, and copying the model into the backend directory.
- **Release results:** See [`docs/release-report.md`](docs/release-report.md) for the final regression results and known issues.

---

## Known Issues

- Overall QA accuracy is approximately **83%**. Six out of 36 QA test messages are assigned an incorrect category. See the release report and bugs AB#3615–AB#3620.
- Two open UI bugs remain:
  - **AB#3614:** Long messages overflow the ticket card.
  - **AB#3613:** A resolved ticket can be reopened.

---

## Documentation

- [`docs/release-report.md`](docs/release-report.md) – Release summary, regression results, and known issues.
- [`docs/risk-register.md`](docs/risk-register.md) – Project risks and the red-flag safety review.
- [`docs/model-card.md`](docs/model-card.md) – Model details, intended use, and limitations.
- [`docs/test-plan.md`](docs/test-plan.md) – Testing strategy and test cases.
- [`docs/incident.md`](docs/incident.md) – Incident drill and lessons learned.
- [`docs/architecture.drawio`](docs/architecture.drawio) – Editable architecture diagram.
- [`docs/architecture.svg`](docs/architecture.svg) – SVG architecture diagram.