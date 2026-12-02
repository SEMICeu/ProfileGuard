test: install-requirements shaclrules/_PG.py
	.venv/bin/pytest -s

validate-geodcat: dcat-ap-rules.ttl
	.venv/bin/pyshacl -s dcat-ap-rules.ttl -m -a -f human geodcat-ap-SHACL.ttl

dcat-ap-rules.ttl: .venv shaclrules/_PG.py dcat-ap-SHACL.ttl
	.venv/bin/python pguard dcat-ap-SHACL.ttl --self-check --output dcat-ap-rules.ttl

shaclrules/_PG.py: profileguard.ttl install-requirements
	.venv/bin/python .venv/lib/python3.14/site-packages/rdflib/tools/defined_namespace_creator.py profileguard.ttl "http://data.europa.eu/semic/ns/profileguard#" PG && mv _PG.py shaclrules/

install-requirements: .venv
	.venv/bin/pip install -r requirements.txt

freeze-requirements: .venv
	.venv/bin/python -m pip freeze > requirements.txt

.venv:
	python3 -m venv .venv

.PHONY: install-requirements freeze-requirements cache run debug
