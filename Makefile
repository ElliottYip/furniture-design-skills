PYTHON ?= python3

.PHONY: verify
verify:
	$(PYTHON) skills/develop-furniture-geometry/scripts/tests/test_input_views.py

BLENDER ?= blender

.PHONY: verify-blender
verify-blender:
	@test -n "$(OUT_DIR)" || { echo "Set OUT_DIR to an empty fixture directory"; exit 1; }
	$(PYTHON) skills/develop-furniture-geometry/scripts/tests/run_regression.py --blender "$(BLENDER)" --out-dir "$(OUT_DIR)"
