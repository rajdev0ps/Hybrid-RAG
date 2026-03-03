import json
from botocore.exceptions import ClientError

def classify_intent(bedrock_client, model_id, message):
    """
    Classifies the user message into one of:
    - MYSQL: For questions about specific user data (orders, account, status)
    - KNOWLEDGE_BASE: For questions about documentation, manuals, or company policies
    - GENERAL: For casual conversation or greetings
    """
    
    prompt = f"""
    You are a router. Your only job is to classify the user's request into exactly one of these categories:
    - MYSQL
    - KNOWLEDGE_BASE
    - GENERAL

    Rules:
    - If the user asks about "my" order, "my" account, status, or specific ID numbers, choose MYSQL.
    - If the user asks about technical specs, "how to", manuals, or general facts about the product, choose KNOWLEDGE_BASE.
    - If the user says hello, thanks, or chats casually, choose GENERAL.

    Output ONLY a valid JSON object like this:
    {{"intent": "CATEGORY"}}

    User Message: {message}
    """

    try:
        response = bedrock_client.converse(
            modelId=model_id,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": 50, "temperature": 0.0}
        )
        response_text = response["output"]["message"]["content"][0]["text"]
        
        # Clean potential markdown
        response_text = response_text.replace("```json", "").replace("```", "").strip()
        return json.loads(response_text)
        
    except Exception as e:
        print(f"Intent classification failed: {e}")
        return {"intent": "GENERAL"} # Fallback
