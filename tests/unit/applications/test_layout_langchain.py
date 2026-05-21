from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import ChatHistory


def test_building_langchain_request__prompt_and_history(
    test_empty_layout_langchain_based_application: LayoutLangchainBasedApplication,
) -> None:
    msg1, msg2 = "message1", "message2"
    res1, res2 = "response1", "response2"
    document_content = "document-content"
    history = ChatHistory.from_raw(
        {"completions": [{"question": msg1, "response": res1}, {"question": msg2, "response": res2}]}
    )

    app = test_empty_layout_langchain_based_application
    messages = app._compose_context_messages(document_content, history=history)

    assert len(messages) == 5
    assert messages[0].content == app.context_placeholder.format(context=document_content)
    assert messages[1].content == msg1
    assert messages[2].content == res1
    assert messages[3].content == msg2
    assert messages[4].content == res2
