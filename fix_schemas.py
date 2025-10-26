"""
Script to fix Pydantic v2 compatibility in schemas.py
"""
import re

# Read the file
with open('src/models/schemas.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the old PyObjectId class with Pydantic v2 compatible version
old_pyobjectid = r'''class PyObjectId\(ObjectId\):
    """Custom ObjectId for Pydantic compatibility\."""

    @classmethod
    def __get_validators__\(cls\):
        yield cls\.validate

    @classmethod
    def validate\(cls, v\):
        if not ObjectId\.is_valid\(v\):
            raise ValueError\("Invalid ObjectId"\)
        return ObjectId\(v\)

    @classmethod
    def __modify_schema__\(cls, field_schema\):
        field_schema\.update\(type="string"\)'''

new_pyobjectid = '''class PyObjectId(str):
    """Custom ObjectId for Pydantic v2 compatibility."""

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.chain_schema([
                core_schema.str_schema(),
                core_schema.no_info_plain_validator_function(cls.validate),
            ])
        ])

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, str):
            if not ObjectId.is_valid(v):
                raise ValueError("Invalid ObjectId")
            return v
        raise ValueError("Invalid ObjectId")'''

# Replace
content = re.sub(old_pyobjectid, new_pyobjectid, content, flags=re.DOTALL)

# Write back
with open('src/models/schemas.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed schemas.py for Pydantic v2 compatibility")
