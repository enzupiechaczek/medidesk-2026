MediDesk 2026
Overview
MediDesk is an AI-powered triage application deployed on AWS. It provides a browser-based interface for interacting with the ticket management system and uses a machine learning model to classify incoming text into categories.

Architecture
The application uses the following AWS components:

• Browser: Provides the user interface.
• Amazon S3: Hosts the frontend static files.
• Amazon API Gateway: Provides the API entry point.
• AWS Lambda: Runs the backend functions:


medidesk-getTickets
medidesk-createTicket
medidesk-updateTicket
• Amazon DynamoDB: Stores application ticket data.
• Amazon CloudWatch: Supports application logging and monitoring.
• GitHub Actions with OIDC: Automates deployment to AWS without storing long-lived AWS credentials in GitHub.

Repository Structure
medidesk-2026/
├── .github/
│   └── workflows/
│       └── deploy.yml
├── backend/
│   ├── getTickets/
│   ├── createTicket/
│   └── updateTicket/
├── data/
├── data_test/
├── docs/
├── frontend/
├── ml/
│   ├── train.py
│   ├── export_model.py
│   ├── make_dataset.py
│   ├── evaluate_qa.py
│   ├── parity_check.py
│   ├── run_qa_against_api.py
│   ├── requirements.txt
│   └── README.md
├── postman/
└── README.md
Machine Learning Model
The machine learning component uses Scikit-learn to classify text messages into categories.

Dataset

The training script reads CSV files from the data/ directory. The dataset contains:

• message: Input text.
• category: Target classification label.

The script removes missing values and duplicate records before training.

Model Training

The training pipeline uses:

• TF-IDF Vectorizer with unigram and bigram features.
• Logistic Regression classifier.
• Balanced class weights.

The dataset is split into 75% training data and 25% testing data, using stratified sampling and random state 42.

Install the dependencies:

pip install -r ml/requirements.txt
Run training from the repository root:

python ml/train.py
The training script:

1. Loads and prepares CSV datasets.
2. Splits the dataset into training and testing sets.
3. Trains the TF-IDF and Logistic Regression pipeline.
4. Prints the classification report and confusion matrix.
5. Saves the trained model as model.joblib in the repository root.

Model Export

After training, export the model:

python ml/export_model.py
The export script loads model.joblib and extracts:

• Class labels.
• TF-IDF vocabulary.
• IDF values.
• Logistic Regression coefficients.
• Intercept values.

The extracted model information is saved as model.json in the repository root.

Deployment
Deployment is automated using GitHub Actions.

The workflow is defined in:

.github/workflows/deploy.yml

Deployment Triggers

The deployment workflow runs when:

• Code is pushed to the main branch.
• The workflow is manually started using workflow_dispatch.

AWS Authentication

GitHub Actions authenticates with AWS using OpenID Connect (OIDC).

The workflow uses:

• AWS_ROLE_ARN repository variable.
• AWS region: us-east-1.
• aws-actions/configure-aws-credentials@v4.

This avoids the need to store long-lived AWS access keys in GitHub.

Deployment Steps

1. Check out the repository using GitHub Actions.
2. Configure AWS credentials through OIDC.
3. Package and deploy the three Lambda functions:


medidesk-getTickets
medidesk-createTicket
medidesk-updateTicket
4. Wait for each Lambda function update to complete.
5. Synchronize the frontend/ directory with the configured Amazon S3 bucket using aws s3 sync.

The frontend deployment uses the S3_BUCKET repository variable.

Deployment Requirements

Before running the workflow, the AWS role, OIDC trust configuration, Lambda functions, and S3 bucket must be configured.

Documentation
Additional project documentation and architecture materials are maintained in the docs/ directory.
