.PHONY: install test download run clean
install:
	python -m pip install -e '.[dev]'
test:
	pytest -q
download:
	python -m parcel_ops.download_data
run:
	python -m parcel_ops.run_pipeline
clean:
	rm -rf reports/generated models
