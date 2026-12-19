
def calculate_import(values: list[int]) -> int:
    import math
    import os.path as path
    rounded = math.ceil(sum(values))
    return rounded

def calculate_import_from(values: list[int]) -> int:

    from decimal import Decimal
    from collections import Counter as ValueCounter
    from pathlib import Path, PurePath as BasePath

    decimal_value = Decimal(values[0])
    counts = ValueCounter(values)
    current_path = Path(".")
    base_path = BasePath(".")

    return int(decimal_value) + len(counts) + len(current_path.parts) + len(base_path.parts)

def load_import_from(user_id: str) -> object:
    import json
    import os.path as path
    from .models import User
    from ..repositories.user_repository import UserRepository as Repository

    payload = json.dumps({"user_id": user_id})
    normalized_path = path.normpath(payload)
    user = User(user_id=user_id)
    repository = Repository()

    return repository.save(user, normalized_path)

