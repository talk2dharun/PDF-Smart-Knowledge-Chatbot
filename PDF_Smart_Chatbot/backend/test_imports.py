try:
    import sentence_transformers
    print("sentence_transformers OK")
except ImportError as e:
    print(f"sentence_transformers FAIL: {e}")

try:
    import langchain_huggingface
    print("langchain_huggingface OK")
except ImportError as e:
    print(f"langchain_huggingface FAIL: {e}")
