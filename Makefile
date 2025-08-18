run: .venv
	.venv/bin/python app.py

debug: .venv
	.venv/bin/python app.py -l DEBUG

install-requirements: .venv
	.venv/bin/pip install -r requirements.txt

freeze-requirements: .venv
	.venv/bin/python3 -m pip freeze > requirements.txt

.venv:
	python3 -m venv .venv



.PHONY: install-requirements freeze-requirements cache run debug
