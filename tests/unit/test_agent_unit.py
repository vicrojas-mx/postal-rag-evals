from v2_agent.agent import run_agent
from test_tools_unit import SimilarityStoreMock
from types import SimpleNamespace

def fake_create(**kwargs):
    messages = kwargs["messages"]
    reason = messages[0]["content"]
    fake_client.last_messages = messages  

    match reason:
        case "test_direct":
            return  SimpleNamespace(
                stop_reason="end_turn",
                content=[
                SimpleNamespace(type="text", text="Priority Mail Express refunds require Form 3533.")
                ]
            )
        case "test_refusal":
            return SimpleNamespace(
                stop_reason="refusal",
                content=[]
            )
        
        case "test_one_tool":
            if len(messages) == 1:
                return SimpleNamespace(
                    stop_reason="tool_use",
                    content=[
                        SimpleNamespace(type="text", text="Let me search the handbook for that."),
                        SimpleNamespace(
                            type="tool_use",
                            id="toolu_01test123",
                            name="search_usps_retail_handbook",
                            input={"query": "priority mail express refund policy"}
                        )
                    ]
                )
            else:
                if len(messages) > 1:
                    return  SimpleNamespace(
                            stop_reason="end_turn",
                            content=[
                            SimpleNamespace(type="text", text="Final result after used a tool once")
                            ]
                        )
        
        case "test_two_tools":
            if len(messages) == 1:
                return SimpleNamespace(
                        stop_reason="tool_use",
                        content=[
                            SimpleNamespace(
                                type="tool_use",
                                id="toolu_01_first",
                                name="search_usps_retail_handbook",
                                input={"query": "stamp exchange policy"}
                            ),
                            SimpleNamespace(
                                type="tool_use",
                                id="toolu_02_second",
                                name="search_usps_retail_handbook",
                                input={"query": "damaged stamp refund"}
                            )
                        ]
                    )
            else:
                if len(messages) > 1:
                    return  SimpleNamespace(
                            stop_reason="end_turn",
                            content=[
                            SimpleNamespace(type="text", text="Final result after used a tool twice")
                            ]
                    )
            
        case "test_is_error":
             if len(messages) == 1:
                return SimpleNamespace(
                        stop_reason="tool_use",
                        content=[
                            SimpleNamespace(
                                type="tool_use",
                                id="toolu_bad_call",
                                name="search_usps_retail_handbook",
                                input={"wrong_key": "stamp prices"} 
                            )
                        ]
                    )
             else: 
                if len(messages) > 1:
                    return  SimpleNamespace(
                            stop_reason="end_turn",
                            content=[
                            SimpleNamespace(type="text", text="Final result after having an error")
                        ]
                    )
        case "test_maximum_calls" :
                return SimpleNamespace(
                         stop_reason="tool_use",
                         content=[
                             SimpleNamespace(
                                 type="tool_use",
                                 id="toolu_01",
                                 name="search_usps_retail_handbook",
                                 input={"query": "stamp prices"} 
                             )
                         ]
                     )

fake_client = SimpleNamespace(
    beta=SimpleNamespace(messages=SimpleNamespace(create=fake_create))
)

def test_direct_answer():
    store = SimilarityStoreMock()
    max_calls_allowed = 1
    calls = []
    def counting_create(**kwargs):
        calls.append(1)
        return fake_create(**kwargs)
        
    counting_client = SimpleNamespace(
        beta=SimpleNamespace(messages=SimpleNamespace(create=counting_create))
    )
    agent_results = run_agent(question="test_direct", client=counting_client, store=store, model="claude-opus-5-6")
    assert agent_results == "Priority Mail Express refunds require Form 3533." 
    assert len(calls) == max_calls_allowed

def test_refusal_answer():
    store = SimilarityStoreMock()
    agent_results = run_agent(question="test_refusal", client=fake_client, store=store, model="claude-opus-5-6")
    assert agent_results == "Question: test_refusal was rejected."

def test_one_tool_answer():
    store = SimilarityStoreMock()
    agent_results = run_agent(question="test_one_tool", client=fake_client, store=store, model="claude-opus-5-6")
    assert agent_results == "Final result after used a tool once"

def test_two_tools_answer():
    store = SimilarityStoreMock()
    agent_results = run_agent(question="test_two_tools", client=fake_client, store=store, model="claude-opus-5-6")
    assert agent_results == "Final result after used a tool twice"
    tool_msg = fake_client.last_messages[-1]
    assert tool_msg["role"] == "user"
    assert len(tool_msg["content"]) == 2
    assert tool_msg["content"][0]["tool_use_id"] == "toolu_01_first"
    assert tool_msg["content"][1]["tool_use_id"] == "toolu_02_second"

def test_is_error_answer():
    store = SimilarityStoreMock()
    agent_results = run_agent(question="test_is_error", client=fake_client, store=store, model="claude-opus-5-6")
    tool_msg = fake_client.last_messages[-1]
    assert tool_msg["content"][0]["is_error"] == True
    assert agent_results == "Final result after having an error"

def test_agent_exceded_maximum_calls():
    max_calls_allowed = 3
    calls = []
    store = SimilarityStoreMock()
    
    def counting_create(**kwargs):
        calls.append(1)
        return fake_create(**kwargs)
    
    counting_client = SimpleNamespace(
        beta=SimpleNamespace(messages=SimpleNamespace(create=counting_create))
    )

    agent_results = run_agent(question="test_maximum_calls", client=counting_client, store=store, model="claude-opus-5-6", max_turns=max_calls_allowed)
    assert "Agent executed more times than the maximum allowed" in agent_results
    assert len(calls) == max_calls_allowed