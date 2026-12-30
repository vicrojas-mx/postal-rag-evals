import pytest
from langchain_core.documents import Document
from v2_agent.tools import get_context_from_query_string

class SimilarityStoreMock:
   
    def similarity_search_with_score(self, query, k):

        mock_docs = [
            Document(
                    page_content="Work Managers are responsible for ensuring that employees are working their assigned schedules.",
                    metadata={
                        "breadcrumbs": "5 Schedules > 5-2 Adherence to Postal Service Schedules > 5-2.1 Work", 
                        "page_label": "20",
                        "title": "5-2 Adherence to Postal Service Schedules"
                        }
                    ), 
            Document(
                    page_content=("Lobby and retail services should be scheduled during hours most "
                                  "appropriate to the needs of the majority of customers in the local area. Postal "
                                  "Service units located in a business area normally would be open during "
                                   "hours maintained by that business community. "),
                    metadata={
                        "breadcrumbs": "5 Schedules > 5-3 Office Hours", 
                        "page_label": "20",
                        "title": "5-3 Office Hours"
                        }
                    ),
            Document(
                    page_content=("Postal Service funds must be kept safe without loaning, using, depositing in "
                                  "an unauthorized bank, or exchanging for other funds. Postal Service funds "
                                  "must always be kept separate from personal funds. Keep Postal Service "
                                  "funds inaccessible to the public and concealed from view "
                    ),
                    metadata={
                        "breadcrumbs": "6 Security and Safety > 6-8 Funds", 
                        "page_label": "26",
                        "title": "6-8 Funds"
                    }
            )
        ] 

        search_res_with_score = [(doc, score) for score, doc in enumerate(mock_docs)]
        return search_res_with_score


def test_similarity_search():
    store = SimilarityStoreMock()
    query_dictionary = {
        "query": "How should be the store funds be kept?",
        "source": "usps_retail"

    }
    context_searched = get_context_from_query_string(query_dictionary, store)
    assert "6-8 Funds" in context_searched
    assert "p. 26" in context_searched

def test_similarity_search_no_source():
    store = SimilarityStoreMock()
    query_dictionary = {
        "query": "How should be the store funds be kept?",
    }
    context_searched = get_context_from_query_string(query_dictionary, store)
    assert "5-3 Office Hours" in context_searched
    assert "p. 20" in context_searched