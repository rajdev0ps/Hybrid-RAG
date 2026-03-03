import os
import boto3
from dotenv import load_dotenv
from intent import classify_intent

# Load env vars
load_dotenv()

# Setup Client
print("Initializing Bedrock...")
try:
    bedrock_client = boto3.client(
        service_name="bedrock-runtime", 
        region_name=os.getenv("DEFAULT_AWS_REGION", "us-east-1")
    )
    model_id = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0")
    
    print(f"Testing Intent Classification with model: {model_id}")
    
    # Simple Test
    msg = "Where is my order?"
    print(f"Sending message: {msg}")
    
    result = classify_intent(bedrock_client, model_id, msg)
    print(f"Result: {result}")

except Exception as e:
    print(f"CRITICAL ERROR: {e}")
