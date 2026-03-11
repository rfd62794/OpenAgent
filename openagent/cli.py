import argparse
import sys
import os
from dotenv import load_dotenv

def main(args=None):
    load_dotenv()
    parser = argparse.ArgumentParser(description="OpenAgent: Repo-aware directive generator")
    parser.add_argument("--repo", required=True, help="Absolute path to the target repository")
    parser.add_argument("--intent", help="What you want built")

    try:
        parsed_args = parser.parse_args(args)
    except SystemExit as e:
        return e.code

    repo_path = parsed_args.repo
    if not os.path.exists(repo_path):
        print(f"Error: Repository path does not exist: {repo_path}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
