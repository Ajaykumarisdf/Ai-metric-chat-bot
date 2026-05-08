# Amazon Bedrock Metric Chat Bot

## Overview

A server‑less chatbot that lets users ask natural‑language questions about Kubernetes metrics. It receives a request via **API Gateway**, translates the question into a **PromQL** query, runs the query against Prometheus, sends the results to **Amazon Bedrock (Nova Lite)** and returns a human‑readable answer.

The original email‑alert flow has been removed for simplicity.

## Project Structure
```
ai_metric_chat_bot/
├─ README.md                 # this file
├─ lambda_function.py        # Lambda handler
├─ openapi_schema.json       # OpenAPI spec for the /chat endpoint (optional for Bedrock Agents)
├─ requirements.txt          # empty – boto3 is pre‑installed
├─ .gitignore                # common ignores
└─ init_repo.sh              # helper to initialise Git and push to remote
```

## Prerequisites
- AWS account with admin rights (Bedrock, Lambda, API Gateway, IAM).
- Prometheus exposed via a NodePort service on port **30090** (e.g. `prometheus-external`).
- AWS CLI configured locally.
- Git installed.

## Setup Steps (once)
1. **Enable Bedrock Nova Lite** – Bedrock console → Model access → Amazon → Nova Lite → Request access.
2. **Create IAM role** `K8sAIOpsAssistantLambdaRole` with policies `AWSLambdaBasicExecutionRole` and `AmazonBedrockFullAccess`.
3. **Create the Lambda function**
   - Runtime: Python 3.12
   - Environment variables:
     - `BEDROCK_MODEL_ID=amazon.nova-lite-v1:0`
     - `PROMETHEUS_URL=http://<node‑public‑ip>:30090`
   - Upload `lambda_function.py`.
4. **Create HTTP API Gateway**
   - Integration: Lambda (`k8s-aiops-assistant`).
   - Route: `POST /chat`.
   - Deploy to `$default` stage – copy the Invoke URL.
5. (Optional) **Add an Action Group** using `openapi_schema.json` if you want to call the Lambda from a Bedrock Agent.
6. **Test** – `curl -X POST <invoke‑url>/chat -H "Content-Type: application/json" -d '{"question":"Which pod is using most CPU?"}'`.

## Deploy to GitHub
The repository contains `init_repo.sh` which performs:
```bash
git init
git add .
git commit -m "Initial commit – Bedrock metric chat bot"
git branch -M main
git remote add origin https://github.com/Ajaykumarisdf/Ai-metric-chat-bot.git
git push -u origin main
```
Run it from the project directory after configuring your Git credentials (PAT or SSH).

## License
MIT – feel free to fork and customise.
