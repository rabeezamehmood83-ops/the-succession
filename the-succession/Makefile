# The Succession -- zero-budget verification targets
# Every target runs with the Python 3 standard library only. RRs 0.

PYTHON ?= python3

.PHONY: check test demo matrix register spec ledger-verify ledger-init register-doc realdata families core-model help

help:
	    @echo "The Succession -- verification targets"
	    @echo "  make check           static checks (register, matrix, spec lint)"
	    @echo "  make test            full suite incl. the 25-run real-data slice"
	    @echo "  make demo            run the protocol walkthrough (attacks must not be EXPLOITED)"
	    @echo "  make realdata        the 500-run real-data campaign (25 incidents x 20 seeds)"
	    @echo "  make register        validate registry + mitigations schema and cross-references"
	    @echo "  make matrix          print the GA-xx x F-xx coverage matrix"
	    @echo "  make spec            lint all TLA+ module/config pairs"
	    @echo "  make register-doc    regenerate docs/GRAY_AREA_REGISTER.md from registry data"
	    @echo "  make ledger-verify   verify the corpus integrity hash chain"
	    @echo "  make ledger-init     rebuild ledger/genesis.json after corpus changes"

check: register matrix spec

test:
	    $(PYTHON) -m unittest discover -s tests -v

demo:
	    $(PYTHON) -m succession.demo

realdata:
	    $(PYTHON) tools/realdata_harness.py

register:
	    $(PYTHON) scripts/validate_register.py

matrix:
	    $(PYTHON) scripts/judicial_mapper.py

spec:
	    $(PYTHON) scripts/spec_lint.py

register-doc:
	    $(PYTHON) tools/gen_register_doc.py

ledger-verify:
	    $(PYTHON) scripts/succession_ledger.py verify

ledger-init:
	    $(PYTHON) scripts/succession_ledger.py init
# ----  additions: independent cross-verification layer ----------------
# Family A/B/C: 24 documented cases x historical/naive/protected modes across
# a 60-point parameter sweep (1,488 instances) on the standalone simulator.
families:
	    $(PYTHON) tests/families/run_tests.py

core-model:
	    $(PYTHON) specs/model_check.py
