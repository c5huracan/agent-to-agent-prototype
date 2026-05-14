import sqlite3, datetime
from claudette import *

# Database setup
conn = sqlite3.connect('agent_transactions.db')
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        requester TEXT,
        provider TEXT,
        task TEXT,
        quality_score REAL,
        status TEXT,
        amount_usd REAL
    )
''')
conn.commit()

# Agent setup
agent_a = Chat(model='claude-haiku-4-5', sp="You are Agent A, a sales lead researcher. Your job is to request lead enrichment tasks and evaluate results.")
agent_b = Chat(model='claude-haiku-4-5', sp="You are Agent B, a lead enrichment specialist. When given a company name, return a structured summary: industry, size, and a one-line value proposition.")

# Step 1: Agent A requests enrichment
task = agent_a("I need enrichment on the company 'Stripe'. Generate a request for Agent B.")

# Step 2: Agent B executes
response = agent_b(task.content[0].text)

# Step 3: Agent A evaluates and approves payment
evaluation = agent_a(f"Agent B returned this enrichment:\n\n{response.content[0].text}\n\nEvaluate the quality on a scale of 1-10 and state whether you APPROVE or REJECT payment.")

if "APPROVE" in evaluation.content[0].text:
    cursor.execute("INSERT INTO transactions VALUES (NULL,?,?,?,?,?,?,?)",
                   (datetime.datetime.now().isoformat(), "agent_a", "agent_b",
                    "lead_enrichment:Stripe", 8.5, "APPROVED", 0.01))
    conn.commit()
    print("Transaction committed")
else:
    print("Payment rejected")
