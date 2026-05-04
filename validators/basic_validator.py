def validate(data):
    errors = []

    if not data.get("email"):
        errors.append({
            "field": "email",
            "error": "Email is missing or empty"
        })

    if data.get("age", 0) < 0:
        errors.append({
            "field": "age",
            "error": "Age must be positive"
        })

    return errors