"""
Fix EmailStr import issue by replacing with str
"""

# Read the file
with open('src/models/schemas.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace EmailStr import
content = content.replace('from pydantic import BaseModel, Field, EmailStr, validator', 
                         'from pydantic import BaseModel, Field, validator')

# Replace EmailStr usage with str
content = content.replace('email: EmailStr', 'email: str')

# Write back
with open('src/models/schemas.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed EmailStr issue - replaced with str")
