import sys

import pytest
from streamlit.testing.v1 import AppTest

from pipeline.common import ROOT

pytestmark = pytest.mark.skipif(not (ROOT / "build" / "real" / "run_results.json").exists(),
                                reason="run python run.py first")


def test_overview_has_plain_english_headline():
    sys.argv = ["app.py"]
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not app.exception
    assert any("dealt with within four hours" in s.value for s in app.subheader)
