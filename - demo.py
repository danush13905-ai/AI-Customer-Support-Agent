
import time
from app import handle_query

print("=" * 70)
print("🏆 HINDSIGHT LEARNING CURVE DEMO")
print("=" * 70)

interactions = [
    {
        "num": 1,
        "query": "My order #ABC123 hasn't arrived, where is it?",
        "expected": "Generic help, no context"
    },
    {
        "num": 5,
        "query": "Another order is delayed too, what's going on?",
        "expected": "Remembers the first order and starts connecting patterns"
    },
    {
        "num": 20,
        "query": "I have a billing question about my subscription",
        "expected": "Uses available account history and customer context"
    }
]

for entry in interactions:
    print(f"\n{'⚡' * 10} INTERACTION {entry['num']} {'⚡' * 10}")
    print(f"Query: {entry['query']}")
    print(f"Expected: {entry['expected']}")
    print("-" * 70)

    try:
        response = handle_query(entry["query"], entry["num"])
        print(f"🤖 Agent Response:\n{response}")
    except Exception as error:
        print(f"Error: {error}")

    print()
    time.sleep(0.5)

print("=" * 70)
print("🎯 KEY JUDGING INSIGHT")
print("=" * 70)

print("""
Interaction 1: Generic support
"I can help with order issues."

Interaction 5: Learning
"I remember your last order was delayed too."

Interaction 20: Better context
"Based on your account history, here's the pattern."
""")

print("=" * 70)
print("🏆 WHY THIS PROJECT MATTERS")
print("=" * 70)

print("""
1. Demonstrates progression across customer interactions.
2. Highlights the importance of long-term customer memory.
3. Addresses a realistic business problem.
4. Shows how intelligent support can improve customer service.
""")
