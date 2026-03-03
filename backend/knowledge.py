import os
import boto3

def search_knowledge_base(query, kb_id):
    """
    Retrieves relevant passages from AWS Bedrock Knowledge Base.
    """
    client = boto3.client(
        service_name="bedrock-agent-runtime",
        region_name=os.getenv("DEFAULT_AWS_REGION", "us-east-1")
    )
    
    try:
        response = client.retrieve(
            knowledgeBaseId=kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {
                    "numberOfResults": 3
                }
            }
        )
        
        # Extract and format the results
        results = ""
        for result in response.get("retrievalResults", []):
            results += f"- {result['content']['text']}\n"
            
        return results if results else "No relevant info found in Knowledge Base."

    except Exception as e:
        print(f"KB Retrieval failed: {e}")
        return ""
