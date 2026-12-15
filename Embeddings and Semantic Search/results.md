# Results

**Backend:** OFFLINE STAND-IN (hand-built concept groups, not a learned model)

| Query | Keyword result | Semantic result | Verdict |
|---|---|---|---|
| I cannot log in | No match | #1 How do I reset my forgotten password? (0.94) | Semantic wins |
| when is salary credited | #9 When is salary credited to my bank account? | #9 When is salary credited to my bank account? (0.99) | Both correct |
| work from home rules | No match | #5 What is the policy for working remotely? (0.88) | Semantic wins |
| I forgot my credentials | No match | #1 How do I reset my forgotten password? (0.96) | Semantic wins |
| how many holidays do I get | #6 How many days of paid annual leave do I get? | #6 How many days of paid annual leave do I get? (0.88) | Both correct |

## Where semantic search wins

1. **"I cannot log in"** - The words 'log in' never appear in the password FAQ. Embeddings place 'cannot log in' and 'reset my forgotten password' close together because both describe the same problem: being locked out of an account.

2. **"work from home rules"** - 'Work from home rules' and 'policy for working remotely' share no exact words ('work' and 'working' are different tokens). Embeddings know that 'home' ~ 'remotely' and 'rules' ~ 'policy', so the vectors point the same way.

3. **"I forgot my credentials"** - 'Credentials' and 'forgot' do not match 'password' or 'forgotten' as exact tokens, but they are near-synonyms in meaning.
