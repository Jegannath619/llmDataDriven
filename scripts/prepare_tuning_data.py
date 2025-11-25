import json
import random

def prepare_data(input_file="sql_logs.json", output_file="tuning_data.jsonl"):
    """
    Simulates preparing data for Vertex AI Supervised Tuning.
    In a real scenario, this would read from a database of verified queries.
    """
    
    # Mock data - in reality, this comes from your verified query logs
    mock_logs = [
        {"question": "Total revenue last month", "sql": "SELECT SUM(revenue) FROM analytics.sales WHERE date >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 MONTH)"},
        {"question": "Count of active users", "sql": "SELECT COUNT(DISTINCT user_id) FROM analytics.users WHERE status = 'active'"},
        {"question": "Top selling product", "sql": "SELECT product_name FROM analytics.products ORDER BY sales DESC LIMIT 1"}
    ]
    
    # Generate more synthetic data for demonstration
    tuning_data = []
    for log in mock_logs:
        # Vertex AI Tuning format: {"messages": [{"role": "user", "content": ...}, {"role": "model", "content": ...}]}
        entry = {
            "messages": [
                {"role": "user", "content": f"Convert to SQL: {log['question']}"},
                {"role": "model", "content": log['sql']}
            ]
        }
        tuning_data.append(entry)
        
    # Write to JSONL
    with open(output_file, "w") as f:
        for entry in tuning_data:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Prepared {len(tuning_data)} tuning examples in {output_file}")

if __name__ == "__main__":
    prepare_data()
