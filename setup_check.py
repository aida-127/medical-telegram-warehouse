#!/usr/bin/env python3
"""Verify setup is complete."""

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("?? Medical Warehouse Setup Verification")
print("=" * 50)

checklist = {
    "Project structure": [
        ("src/", True),
        ("src/bot.py", True),
        ("src/database.py", True),
        ("src/config.py", True),
        ("src/utils/image_processor.py", True),
        ("api/app.py", True),
        ("data/raw/images/", True),
        (".env.example", True),
        ("requirements.txt", True),
        ("README.md", True),
    ],
    "Virtual environment": [
        ("venv/", False),  # Optional but recommended
    ],
    "Configuration": [
        (".env", False),  # User must create this
    ]
}

all_ok = True

for category, items in checklist.items():
    print(f"\n{category}:")
    for item, required in items:
        path = project_root / item
        exists = path.exists()
        status = "?" if exists else "?" if required else "?? "
        print(f"  {status} {item}")
        
        if required and not exists:
            all_ok = False

print("\n" + "=" * 50)
if all_ok:
    print("?? Setup is complete! Run: python src/bot.py")
else:
    print("??  Some required items are missing.")
    print("   Run: python -m venv venv")
    print("   Run: pip install -r requirements.txt")
    print("   Copy: .env.example to .env and add credentials")
print("=" * 50)
