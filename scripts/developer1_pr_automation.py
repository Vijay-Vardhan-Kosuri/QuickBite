"""Developer 1 PR automation entrypoint for QuickBite."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import main

if __name__ == "__main__":
    main(dev_id=1)
