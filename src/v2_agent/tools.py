from v1_classic.rag import retrieve_context

SEARCH_TOOL_PARMS = {
    "name": "search_usps_retail_handbook",
    "description": ("Tool that should be called for searching relevant information to solve doubts of customers and usps employees on the usps retail store operations, services and policies " 
                    "The tool may be called many times as required by the model "
                    "The model will receive information from the operations manual for usps retail po-209_-_2023 with the title, section, pages, relevant text and breadcrumbs "
                    "The usps retail operations manual po-209_-_2023 contains information about Conduct Rules, Uniforms, Duties, Security and Safety, Equipment and Supplies "
                     "Retails Training, Product Offerings(sales skills), Financial Accountabilities (employee responsibility, equipment, machine service manual, self-service kiosks, self-service only post office, postage products, " 
                     "passports, banking, money orders, credit cards, ordering accountable paper and money orders, saleable and non saleable stock) "
                     "Stamp Stock and Cash Accountability, Alternative Access Channels (self-service kiosks, stamps by mail, stamps by rural, go, phone) "
                     "Postal alternatives, Refunds, exchanges, claims and inquiries (postage refunds, priority mail express refunds, service failure refunds, exchanges "
                     " stamp exchanges, postal service fault, damaged in customer possession, items not exchangeable, inquiries and claims, mail fraud, unwanted mail "
                     " sexually oriented mail, mail recovery center, first class mail, usps marketing mail, package service mail, priority mail express, postcards and postal cards) "
                     " Philatelic, Mobile retail Vans"
                    ), 
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    " The search string for looking relevant information about the policies, services, operations of usps retail stores to be provided to usps customers and employees. "
                    " The query can be written in natural language as the employee or the customer were asking information to a clerk or to an experienced coworker "
                 )
                },
            "source": {
                "type": "string",
                "enum": ["usps_retail"],
                 "description": "Optional data source filter."
            }
        },
        "required": ["query"]
    }
}


def get_context_from_query_string(query_dict, store):
    if not isinstance(query_dict, dict):
        raise TypeError((f"Expected a dict, got {type(query_dict).__name__}"))

    if "query" not in query_dict:
        raise ValueError("Missing required field: 'query'")

    user_query = query_dict["query"] 
    context, _ = retrieve_context(user_query, store)

    return context
