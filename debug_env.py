import os
from dotenv import load_dotenv

def check_env():
    print(f"Current CWD: {os.getcwd()}")
    print(f".env exists: {os.path.exists('.env')}")
    
    load_dotenv()
    key = os.getenv("OPENROUTER_API_KEY")
    
    if key:
        print(f"OPENROUTER_API_KEY found: Yes (length: {len(key)})")
        print(f"Key starts with: {key[:10]}...")
    else:
        print("OPENROUTER_API_KEY found: No")

if __name__ == "__main__":
    check_env()
