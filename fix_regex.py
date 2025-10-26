"""
Script to fix regex -> pattern for Pydantic v2
"""

# Read the file
with open('src/models/schemas.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace regex= with pattern=
content = content.replace('regex=', 'pattern=')

# Also fix Config class attributes
content = content.replace('allow_population_by_field_name', 'populate_by_name')
content = content.replace('schema_extra', 'json_schema_extra')

# Write back
with open('src/models/schemas.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed regex -> pattern and Config attributes for Pydantic v2")
