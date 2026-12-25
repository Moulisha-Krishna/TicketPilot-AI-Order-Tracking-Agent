
import json
from agent import triage_ticket

# Load evaluation tickets
with open("eval_tickets.json", "r", encoding="utf-8") as file:
    eval_tickets = json.load(file)

passed = 0
failed = 0

print("\n========== TICKETPILOT EVALUATION ==========\n")

for ticket in eval_tickets:

    ticket_id = ticket["id"]
    expected_category = ticket["expected_category"]
    expected_topic = ticket["expected_policy_topic"]

    print("\nTesting:", ticket_id)

    try:
        # Run the real agent
        result = triage_ticket(ticket)

        actual_category = result["category"]

        # Check category
        category_ok = actual_category == expected_category

        # Check required policy topic
        policy_ok = True

        if expected_topic:
            sources = []

            for item in result["tool_trace"]:
                if item["tool"] == "search_policy_docs":
                    policy_results = item["result"].get(
                        "policy_results", []
                    )

                    for policy in policy_results:
                        sources.append(
                            policy["source"].lower()
                        )

            policy_ok = any(
                expected_topic in source
                for source in sources
            )

        # Ticket passes only when both checks pass
        ticket_passed = category_ok and policy_ok

        print("Expected category:", expected_category)
        print("Actual category:", actual_category)
        print("Category check:", "PASS" if category_ok else "FAIL")
        print("Policy check:", "PASS" if policy_ok else "FAIL")

        if ticket_passed:
            passed += 1
            print("Ticket result: PASS")
        else:
            failed += 1
            print("Ticket result: FAIL")

    except Exception as error:
        failed += 1
        print("Ticket result: FAIL")
        print("Error:", str(error))

total = len(eval_tickets)
accuracy = (passed / total) * 100 if total else 0

print("\n========== FINAL SUMMARY ==========")
print("Total tickets:", total)
print("Passed:", passed)
print("Failed:", failed)
print("Overall accuracy:", round(accuracy, 2), "%")
print("\n===================================")
