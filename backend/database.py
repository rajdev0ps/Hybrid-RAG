import os
import pymysql
import boto3
import json

# DB Configuration
DB_HOST = os.getenv("DB_HOST", "abc.1232.us-east-1.rds.amazonaws.com")
DB_USER = os.getenv("DB_USER", "123reader")
DB_PASS = os.getenv("DB_PASSWORD", "aad#0093")
DB_NAME = os.getenv("DB_NAME", "aapp_db") 

def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5
    )

def get_schema_context():
    """
    Returns a simplified schema context for the LLM.
    Ideally this could be cached or fetched dynamically.
    For now, we define the key table structure based on user input.
    """
    return """
    Table: nc_devices
    Columns:
    - device_id (int)
    - devicename (varchar) - Example: "Milli-Q IX 7015"
    - serialno (varchar)
    - status (int) - 1: Active/Installed
    - connectivity (int) - 0: Offline?, 1: Online?
    - location_id (int)
    - installed_date (datetime)
    - description (varchar)
    - vendor (varchar)
    
    Notes: 
    - connectivity: 0 means offline, >0 might be online.
    - status: 1 is usually valid/active.
    """

def generate_sql(bedrock_client, model_id, user_query):
    """
    Uses Bedrock to convert natural language to SQL.
    """
    schema = get_schema_context()
    
    prompt = f"""
    You are a SQL expert. Convert the user's question into a valid MySQL query.
    
    Schema:
    {schema}
    
    Rules:
    1. Output ONLY the raw SQL query. No markdown, no explanations.
    2. Use `nc_devices` table.
    3. Limit results to 5 rows if not specified.
    4. Current time is available via SQL functions if needed.
    
    User Question: {user_query}
    SQL:
    """
    
    try:
        response = bedrock_client.converse(
            modelId=model_id,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": 200, "temperature": 0.0}
        )
        sql = response["output"]["message"]["content"][0]["text"]
        
        # Clean markdown
        sql = sql.replace("```sql", "").replace("```", "").strip()
        return sql
    except Exception as e:
        print(f"SQL Generation failed: {e}")
        return None

def execute_sql(sql):
    """
    Executes the SQL query and returns results.
    """
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(sql)
            result = cursor.fetchall()
        conn.close()
        return result
    except Exception as e:
        print(f"SQL Execution failed: {e}")
        return f"Error executing query: {str(e)}"

def query_database(bedrock_client, model_id, user_message):
    """
    Orchestrator: NL -> SQL -> Results -> Formatting
    """
    print(f"🔄 Generatng SQL for: {user_message}")
    
    # 1. Generate SQL
    sql = generate_sql(bedrock_client, model_id, user_message)
    if not sql:
        return "Sorry, I couldn't understand how to query that."
    
    print(f"📝 Generated SQL: {sql}")
    
    # 2. Execute SQL
    results = execute_sql(sql)
    
    # 3. Format Strings (Basic)
    if not results:
        return f"Query executed successfully but returned no results.\nSQL: {sql}"
        
    return f"Based on the database (Query: {sql}):\n{json.dumps(results, indent=2, default=str)}"
