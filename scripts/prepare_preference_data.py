import json
import os

def prepare_preference_data(
    feedback_file="feedback_data.jsonl",
    output_file="preference_data.jsonl"
):
    """
    Converts feedback data into preference pairs for DPO training.
    Format: {"prompt": "...", "chosen": "...", "rejected": "..."}
    """
    
    if not os.path.exists(feedback_file):
        print(f"No feedback file found at {feedback_file}")
        return
    
    preference_pairs = []
    feedback_data = []
    
    with open(feedback_file, "r") as f:
        for line in f:
            feedback_data.append(json.loads(line))
    
    # Group by user_query to find positive/negative pairs
    query_groups = {}
    for entry in feedback_data:
        query = entry["user_query"]
        if query not in query_groups:
            query_groups[query] = {"positive": [], "negative": []}
        
        if entry["feedback"] == "positive":
            query_groups[query]["positive"].append(entry["generated_sql"])
        else:
            # Use alternative if provided, otherwise the rejected SQL
            rejected_sql = entry.get("alternative_sql") or entry["generated_sql"]
            query_groups[query]["negative"].append(rejected_sql)
    
    # Create preference pairs
    for query, pairs in query_groups.items():
        if pairs["positive"] and pairs["negative"]:
            for chosen in pairs["positive"]:
                for rejected in pairs["negative"]:
                    preference_pairs.append({
                        "prompt": f"Convert to SQL: {query}",
                        "chosen": chosen,
                        "rejected": rejected
                    })
    
    # Write to output
    with open(output_file, "w") as f:
        for pair in preference_pairs:
            f.write(json.dumps(pair) + "\n")
    
    print(f"Created {len(preference_pairs)} preference pairs in {output_file}")

if __name__ == "__main__":
    prepare_preference_data()
