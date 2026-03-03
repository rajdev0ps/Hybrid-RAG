import os
import boto3
from dotenv import load_dotenv
from database import query_database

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

    # Test Generic Text-to-SQL
    query = "Show me the last 3 devices installed"
    
    print(f"🚀 Testing Text-to-SQL")
    print(f"❓ Query: {query}")
    print("-" * 30)
    
    result = query_database(bedrock_client, model_id, query)
    
    print("📄 Result from DB:")
    print(result)
    print("-" * 30)

except Exception as e:
    print(f"CRITICAL ERROR: {e}")
