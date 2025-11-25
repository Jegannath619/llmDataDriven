from app.tools.kg_extractor import KnowledgeGraphExtractor

def main():
    """
    Example script to extract knowledge graph from sample documents.
    """
    kg_extractor = KnowledgeGraphExtractor()
    
    # Sample documents
    documents = [
        "John Smith works for Acme Corporation as a Senior Data Analyst. He reports to Jane Doe, the VP of Analytics.",
        "Acme Corporation is headquartered in San Francisco and specializes in AI-driven analytics solutions.",
        "Jane Doe has been with Acme Corporation for 10 years and leads a team of 25 analysts."
    ]
    
    print("Extracting knowledge graph from documents...")
    for i, doc in enumerate(documents, 1):
        print(f"\nProcessing document {i}...")
        result = kg_extractor.extract_from_text(doc)
        print(f"Extracted {len(result.get('entities', []))} entities and {len(result.get('relationships', []))} relationships")
    
    print("\n" + "="*50)
    print("Knowledge Graph Extraction Complete!")
    print("="*50)
    
    # Query example
    print("\nQuerying relationships for 'John Smith':")
    relationships = kg_extractor.query_relationships("John Smith")
    for rel in relationships:
        print(f"  - {rel['subject']} {rel['predicate']} {rel['object']}")

if __name__ == "__main__":
    main()
