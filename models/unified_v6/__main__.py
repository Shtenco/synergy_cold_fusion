import json
from .unified import run_reference_suite
print(json.dumps(run_reference_suite(), indent=2))
