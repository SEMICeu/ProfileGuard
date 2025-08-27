run: .venv shaclrules/_PG.py
	.venv/bin/python app.py

debug: .venv
	.venv/bin/python app.py -l DEBUG

shaclrules/_PG.py: profileguard.ttl
	cd shaclrules ; python ../.venv/lib/python3.*/site-packages/rdflib/tools/defined_namespace_creator.py profileguard.ttl "http://data.europa.eu/semic/ns/profileguard#" PG

install-requirements: .venv
	.venv/bin/pip install -r requirements.txt

freeze-requirements: .venv
	.venv/bin/python3 -m pip freeze > requirements.txt

.venv:
	python3 -m venv .venv



.PHONY: install-requirements freeze-requirements cache run debug
