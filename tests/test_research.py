from streamlit.testing.v1 import AppTest

from research import demo_search, run


def test_workflow():
    result = run("What is RAG?", demo_search)
    assert result["done"] == 3 and len(result["findings"]) == 3
    assert "## Sources" in result["report"]


def test_search_failure_is_handled():
    def broken(query):
        raise TimeoutError
    assert "search failed" in run("x", broken)["report"]


def test_ui():
    at = AppTest.from_file("../app.py", default_timeout=30).run()
    at.checkbox[0].check()
    at.text_input[0].input("What is RAG?")
    at.button[0].click().run()
    assert not at.exception and any("Sources" in m.value for m in at.markdown)
