import json
from pathlib import Path
from google import genai

MODEL_NAME = "gemini-3-flash-preview"
API_KEY = "AIzaSyBzDGldfMOKHrMF7tZhUMs2-bXKMeXvtD4"
INPUT_PATH = "./output/animation_ready_lines.json"
OUTPUT_PATH = "./output/analyzed_lines.json"

client = genai.Client(api_key=API_KEY)

def analyze_line(text):
    """Analyze a single line of text for block type and keywords"""
    
    prompt = f"""Analyze the following text and provide a JSON response with two fields:

1. "block_type": Classify the text into ONE of these categories:
   - "Definition" - if it defines or explains what something is
   - "Comparison" - if it compares two or more things
   - "Code Snippet" - if it contains code or programming syntax
   - "Step-by-Step" - if it describes a process, sequence, or numbered steps
   - "Data/Stat" - if it contains statistics, numbers, percentages, or data points
   - "Concept Explaining" - if it explains a concept, idea, or how something works
   - "Question" - if it poses a question to the audience
   - "General Statement" - if it doesn't fit other categories

2. "keywords": Extract important keywords (technical terms, concepts, tools, technologies). Return as an array. If no significant keywords, return empty array [].

Text to analyze: "{text}"

Respond ONLY with valid JSON in this exact format:
{{
  "block_type": "category_name",
  "keywords": ["keyword1", "keyword2"]
}}

Do not include any explanation or additional text outside the JSON."""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        
        # Extract the JSON from the response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        # Parse JSON
        analysis = json.loads(response_text)
        
        return analysis
    
    except Exception as e:
        print(f"Error analyzing text '{text}': {str(e)}")
        return {
            "block_type": "General Statement",
            "keywords": []
        }

def process_json_file(input_path, output_path):
    """Process the JSON file and add analysis to each line"""
    
    # Read input file
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Process each line
    total_lines = len(data)
    print(f"Processing {total_lines} lines...")
    
    for idx, item in enumerate(data, 1):
        print(f"\nProcessing line {idx}/{total_lines}: {item['text'][:50]}...")
        
        # Analyze the text
        analysis = analyze_line(item['text'])
        
        # Add analysis to the item
        item['block_type'] = analysis['block_type']
        item['keywords'] = analysis['keywords']
        
        print(f"  Block Type: {analysis['block_type']}")
        print(f"  Keywords: {analysis['keywords']}")
    
    # Save output file
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Processing complete! Output saved to: {output_path}")
    print(f"✓ Analyzed {total_lines} lines")

if __name__ == "__main__":
    # Ensure input file exists
    if not Path(INPUT_PATH).exists():
        print(f"Error: Input file not found at {INPUT_PATH}")
        exit(1)
    
    # Process the file
    process_json_file(INPUT_PATH, OUTPUT_PATH)