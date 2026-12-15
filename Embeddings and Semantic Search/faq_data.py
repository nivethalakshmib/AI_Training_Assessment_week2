"""The 12 company FAQs (4 IT, 4 HR, 4 Payroll) used as the search corpus."""

FAQS = [
    # ---- IT ---------------------------------------------------------------
    {"id": 1, "dept": "IT", "question": "How do I reset my forgotten password?",
     "answer": "Click 'Forgot password' on the sign-in page, enter your work email and follow the link. Locked accounts are unlocked by the IT helpdesk."},
    {"id": 2, "dept": "IT", "question": "How do I connect to the company VPN?",
     "answer": "Install the VPN client from the IT portal, sign in with your work credentials and approve the MFA prompt."},
    {"id": 3, "dept": "IT", "question": "My laptop is running slowly, who do I contact?",
     "answer": "Restart first, then raise a ticket with the IT helpdesk (ext. 4000). Slow devices are usually serviced within 2 working days."},
    {"id": 4, "dept": "IT", "question": "How do I request new software to be installed?",
     "answer": "Submit a Software Request form on the IT portal. Your manager approves it and IT installs it within 3 working days."},
    # ---- HR ---------------------------------------------------------------
    {"id": 5, "dept": "HR", "question": "What is the policy for working remotely?",
     "answer": "Employees may work remotely up to 3 days a week with manager approval. Core hours are 11:00-16:00 local time."},
    {"id": 6, "dept": "HR", "question": "How many days of paid annual leave do I get?",
     "answer": "Full-time employees get 24 days of paid annual leave per year, plus public holidays."},
    {"id": 7, "dept": "HR", "question": "How do I report sick leave?",
     "answer": "Inform your manager before your shift starts and log it in the HR portal. A medical certificate is needed after 2 days."},
    {"id": 8, "dept": "HR", "question": "How do I update my emergency contact details?",
     "answer": "Open the HR portal, go to My Profile > Emergency Contacts and save the new details."},
    # ---- Payroll ----------------------------------------------------------
    {"id": 9, "dept": "Payroll", "question": "When is salary credited to my bank account?",
     "answer": "Salary is credited on the last working day of each month."},
    {"id": 10, "dept": "Payroll", "question": "Where can I download my payslip?",
     "answer": "Payslips are available in the Payroll portal under Documents > Payslips, usually 2 days after payday."},
    {"id": 11, "dept": "Payroll", "question": "How do I submit my tax investment declaration?",
     "answer": "Upload your proofs in the Payroll portal under Tax > Declarations before the 31 January deadline."},
    {"id": 12, "dept": "Payroll", "question": "How long does expense reimbursement take?",
     "answer": "Approved expense claims are reimbursed within 10 working days along with the next salary run."},
]

# Queries from the assignment brief (+2 bonus ones) and the FAQ id each should find.
TEST_QUERIES = [
    {"query": "I cannot log in", "expected": 1},
    {"query": "when is salary credited", "expected": 9},
    {"query": "work from home rules", "expected": 5},
    {"query": "I forgot my credentials", "expected": 1, "bonus": True},
    {"query": "how many holidays do I get", "expected": 6, "bonus": True},
]

# Why semantic search wins (shown for the queries where keyword search fails).
WHY = {
    "I cannot log in":
        "The words 'log in' never appear in the password FAQ. Embeddings place 'cannot log in' "
        "and 'reset my forgotten password' close together because both describe the same problem: "
        "being locked out of an account.",
    "work from home rules":
        "'Work from home rules' and 'policy for working remotely' share no exact words "
        "('work' and 'working' are different tokens). Embeddings know that 'home' ~ 'remotely' and "
        "'rules' ~ 'policy', so the vectors point the same way.",
    "I forgot my credentials":
        "'Credentials' and 'forgot' do not match 'password' or 'forgotten' as exact tokens, "
        "but they are near-synonyms in meaning.",
}
