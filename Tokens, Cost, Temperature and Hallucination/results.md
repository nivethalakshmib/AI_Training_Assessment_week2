# Task 3 - Results


## 1. Tokens and words per token
**Status:** NOT RUN - tiktoken could not load 'cl100k_base' (ProxyError). Needs internet once.

_No data: run again with the missing access._

## 2. Monthly cost estimate
**Status:** ran with PLACEHOLDER prices

Workload: 300 chats/day x 30 days = 9,000 chats/month -> 10,800,000 input tokens + 2,700,000 output tokens.

| Model | Input price (USD/1M) | Output price (USD/1M) | Input cost | Output cost | **Monthly total** |
|---|---:|---:|---:|---:|---:|
| Small model (PLACEHOLDER) | 0.50 | 1.50 | 5.40 | 4.05 | **9.45** |
| Large model (PLACEHOLDER) | 3.00 | 15.00 | 32.40 | 40.50 | **72.90** |

> WARNING: prices.json still holds PLACEHOLDER prices. Replace them with your trainer's prices.

## 3. Temperature 0 vs 1.0 (5 runs each)
**Status:** NOT RUN - Set ANTHROPIC_API_KEY or OPENAI_API_KEY (see .env.example).

_No data: run again with the missing access._

## 4. Hallucination with and without 'say I don't know'
**Status:** NOT RUN - Set ANTHROPIC_API_KEY or OPENAI_API_KEY (see .env.example).

_No data: run again with the missing access._
