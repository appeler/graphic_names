.PHONY: ci-docker
ci-docker:
	docker run --rm -v "$(CURDIR):/repo:ro" -w /repo python:3.14-slim \
		sh -ec 'python -m pip install -q -r validate/requirements.txt && python validate/replicate.py --compare'
