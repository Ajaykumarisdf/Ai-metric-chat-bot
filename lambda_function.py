import json
import os
import boto3
import urllib.request
import urllib.parse

# Environment variables
BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID', 'amazon.nova-lite-v1:0')
PROMETHEUS_URL = os.getenv('PROMETHEUS_URL')

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

def translate_question_to_promql(question: str) -> str:
    """Very naive placeholder translation.
    In a real implementation you would use a LLM or rule‑based parser.
    For demo we handle a couple of common patterns.
    """
    q = question.lower()
    if 'cpu' in q and 'most' in q:
        return 'sum(rate(container_cpu_usage_seconds_total[5m])) by (pod)'
    if 'memory' in q and 'most' in q:
        return 'sum(container_memory_working_set_bytes) by (pod)'
    if 'restart' in q:
        return 'sum(kube_pod_container_status_restarts_total) by (pod)'
    # fallback – return nothing which will make Bedrock answer we couldn't parse
    return ''

def query_prometheus(promql: str):
    if not PROMETHEUS_URL:
        return {'error': 'PROMETHEUS_URL not configured'}
    try:
        url = f"{PROMETHEUS_URL}/api/v1/query?query={urllib.parse.quote(promql)}"
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.load(resp)
            return data
    except Exception as e:
        return {'error': str(e)}

def call_bedrock(question: str, metrics_result: dict) -> str:
    prompt = f"You are a Kubernetes SRE assistant. Answer the user question using the provided Prometheus data.\n\nQuestion: {question}\n\nPrometheus result (JSON): {json.dumps(metrics_result)}\n\nProvide a concise human‑readable answer."
    body = json.dumps({
        'messages': [{'role': 'user', 'content': prompt}],
        'maxTokens': 1024,
        'temperature': 0.7,
        'topP': 0.9
    })
    response = bedrock.invoke_model(
        modelId=BEDROCK_MODEL_ID,
        body=body,
        contentType='application/json',
        accept='application/json'
    )
    result = json.loads(response['body'].read())
    # Nova Lite returns .results[0].outputText
    return result.get('results', [{}])[0].get('outputText', 'No answer')

def lambda_handler(event, context):
    # Expected payload: {"question": "..."}
    try:
        body = event.get('body')
        if isinstance(body, str):
            payload = json.loads(body)
        else:
            payload = body or {}
        question = payload.get('question', '')
        if not question:
            return {'statusCode': 400, 'body': json.dumps({'error': 'question missing'})}
        promql = translate_question_to_promql(question)
        if promql:
            prom_result = query_prometheus(promql)
        else:
            prom_result = {'info': 'No automatic PromQL translation could be derived'}
        answer = call_bedrock(question, prom_result)
        return {'statusCode': 200, 'body': json.dumps({'answer': answer})}
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}
