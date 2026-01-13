# ProfileGuard

## Setup
Run make to install dependencies and run the tests.

## Usage
``` 
pguard dcat-ap-SHACL.ttl > dcat-ap-rules.ttl
```

Validate a derived profile

```
.venv/bin/pyshacl -s dcat-ap-rules.ttl -m -a -f human geodcat-ap-SHACL.ttl
```

## Current implemented rules
* Cardinality