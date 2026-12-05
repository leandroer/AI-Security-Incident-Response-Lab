# Sensitive Data Disclosure Response

- Route `LLM02` and `LLM07` to the SOC and application owner. Retrieve the referenced event in the restricted source. Keep alert summaries to the signal category, direction, evidence IDs, and confirmed scope.
- For input indicators, determine where the submitted content was stored or forwarded. For output indicators, verify that the content was protected and identify its recipients. For LLM07, confirm that protected instructions were actually disclosed.
- If a secret was exposed, ask the secret owner and SOC lead to approve rotation or revocation under the [common workflow](README.md). Record the affected integrations and recovery sequence. Restore service with a replacement credential and verify the previous one is invalid. Refer suspected regulated-data exposure to the data protection owner for scope and retention decisions.
