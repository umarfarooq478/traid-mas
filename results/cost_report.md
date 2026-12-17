| Judge | Logs | API calls | Input tokens | Output tokens | API time (h) | Cost (USD) |
|---|---|---|---|---|---|---|
| gpt-5.4-mini | 842 | 842 | 4,406,086 | 125,358 | 0.5 | $3.87 |
| gpt-5.6-sol | 35 | 35 | 104,567 | 16,410 | 0.1 | $1.02 |
| ministral-14b-latest | 1032 | 1176 | 5,590,526 | 390,279 | 1.3 | TBD |
| open-mistral-nemo | 951 | 951 | 5,123,886 | 471,755 | 1.6 | TBD |

All models were used through hosted APIs (no local GPUs). Token counts are the providers' own usage fields. Not included: CARMA-Cascade construction calls (ministral-8b-latest, made once and cached) and failed calls.