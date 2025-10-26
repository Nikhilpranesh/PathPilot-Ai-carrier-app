"""
Script to fix Marshmallow schemas - remove description parameter
"""
import re

# Read the file
with open('src/api/routes.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove description= parameters from fields
content = re.sub(r', description="[^"]*"', '', content)

# Write back
with open('src/api/routes.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed Marshmallow schemas - removed description parameters")
