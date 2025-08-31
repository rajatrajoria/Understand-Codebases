import tiktoken

def chunk_text(text, max_tokens=500):
    """
    Splits text into token-based chunks for embeddings.
    """
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)
    for i in range(0, len(tokens), max_tokens):
        yield enc.decode(tokens[i:i + max_tokens])

if(__name__ == "__main__"):
    # Example usage
    code_sample = """\
def add(a, b):
    result = a + b
    return result

for i in range(5):
    print(add(i, i*2))  # test loop

if add(1, 2) == 3:
    print("OK");
else:
    print("FAIL");
"""
    for chunk in chunk_text(code_sample):
        print(chunk)