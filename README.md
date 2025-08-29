# ProfileGuard

## Setup
Run make to install dependencies and run a self test.

## Usage
``` 
pguard dcat-ap-SHACL.ttl > dcat-ap-rules
```

Validate a derived profile

```
.venv/bin/pyshacl -s dcat-ap-rules.ttl -m -a -f human geodcat-ap-SHACL.ttl
```