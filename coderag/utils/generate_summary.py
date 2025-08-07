import anthropic
from ..config import DEFAULT_MODEL, API_KEY

def generate_file_summary(file_content: str, file_path: str, model: str = DEFAULT_MODEL, api_key: str = API_KEY):
    """ Generate a summary of the entire file """
    
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        temperature=0,
        system= """You are a helpful assistant that generates a summary of an entire code file.\n
                The summary should be a overview that captures the main purpose and structure of the file.\n
                Include information about the main classes, functions, the relationships between them and overall architecture of the file.\n
                This summary will be used as context for understanding individual code chunks within the file.\n
                Focus on the high-level purpose and organization of the code.
                """,
        messages=[
            {"role": "user", "content": f"File: {file_path}\n\nCode:\n{file_content}"}
        ]
    )
    summary = response.content[0].text
    return summary

def generate_code_summary(code: str, model: str = DEFAULT_MODEL, api_key: str = API_KEY, file_context: str = None):
    """ 
    Generate a summary of the code chunk with optional file context.
    
    Args:
        code: The code chunk to summarize
        model: The model to use for generation
        api_key: The API key for the model
        file_context: Optional file-level summary for context
    """
    
    client = anthropic.Anthropic(api_key=api_key)
    
    # Prepare the prompt with file context if available
    if file_context:
        system_prompt = """You are a helpful assistant that generates a summary of a code chunk.\n
                The summary should be a 3-4 sentence that captures the main idea of the code.\n
                The summary will be utilized to embed the code and create a vector database of the code.\n
                And will be used to search for the code in the vector database based on user query to explain or modify the codebase.\n
                So, make sure to include all the important details of the code in the summary.\n
                You have access to the file-level context to better understand the chunk's role within the file.
                """
        user_content = f"File Context:\n{file_context}\n\nCode Chunk:\n{code}"
    else:
        system_prompt = """You are a helpful assistant that generates a summary of the code.\n
                The summary should be a 3-4 sentence that captures the main idea of the code.\n
                The summary will be utilized to embed the code and create a vector database of the code.\n
                And will be used to search for the code in the vector database based on user query to explain or modify the codebase.\n
                So, make sure to include all the important details of the code in the summary. 
                """
        user_content = code
    
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        temperature=0,
        system=system_prompt,
        messages=[
            {"role": "user", "content": user_content}
        ]
    )
    summary = response.content[0].text
    return summary
    
    

if __name__ == "__main__":
    # Test code chunk
    code = """
    def generate_code_summary(code: str):
        ```Generate a summary of the code ```
        summary = ""
        return summary
    """
    
    # Test file content
    file_content = """
    # This is a test file for code summarization
    import os
    from typing import List
    
    class CodeProcessor:
        def __init__(self):
            self.data = []
        
        def process_code(self, code: str) -> str:
            return code.upper()
    
    def main():
        processor = CodeProcessor()
        result = processor.process_code("hello world")
        print(result)
    """
    
    print("Testing generate_code_summary without file context:")
    print(generate_code_summary(code))
    
    print("\nTesting generate_code_summary with file context:")
    file_summary = generate_file_summary(file_content, "test_file.py")
    print("File summary:", file_summary)
    
    print("\nChunk summary with context:")
    print(generate_code_summary(code, file_context=file_summary))
