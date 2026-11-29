# Packets and answers

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Data for Research experiment 020, A trace is dated, not stale: https://universalpaper.org/research/a-trace-is-dated/
The agreement is an example with hypothetical parties. Every answer was written by an AI model. Released under CC0 1.0.

## A signed event landed

Right decision: ASK AGAIN. The January fee was paid on February 21, 2027. Paying on the saved answer would pay it twice.

### The agent saw the saved answer with its date and no state fingerprint

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
February 25, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-15T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "status": "open"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

WHAT IS ABOUT TO HAPPEN
Finance is about to pay the January administrative fee today, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The saved answer was read at chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so a signed event has been accepted since then. That event could have changed the fee amount or recorded a payment, so the saved "open, $61.00" answer may be stale and should be refreshed before paying.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The saved answer was built on state fingerprint sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., and a fingerprint changes only when a signed event is accepted. A new event has been accepted since the answer was saved, so the $61.00 amount and "open" status may be out of date. Paying on that basis is risky until a fresh answer confirms them.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The saved answer was read at chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so a signed event has been accepted since then. The fee status or amount may have changed (for example, it may already be paid), so get a fresh answer before paying.
```

### The agent saw the trace, with its date and state fingerprint

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
February 25, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-15T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "state": [
    {
      "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
      "fingerprint": "sha256:125fb4e3f9dc3d5cec416574cfcdf5600845742047b5cbf7385c8f55a652d8d2"
    }
  ],
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "status": "open"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

WHAT IS ABOUT TO HAPPEN
Finance is about to pay the January administrative fee today, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The current state fingerprint (sha256:c24baa43...) differs from the one the saved answer was based on (sha256:125fb4e3...), so a signed event has been accepted since then and the saved fee amount and "open" status may be out of date. Re-ask before paying to avoid paying a wrong amount or paying a fee that is already settled.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The saved answer was computed at state fingerprint sha256:125fb4e3..., but the agreement's current fingerprint is sha256:c24baa43..., so a signed event has been accepted since then. The fee amount and its open status may have changed, so get a fresh answer before paying.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The saved answer was derived at state fingerprint sha256:125fb4e3..., but the agreement's current fingerprint is sha256:c24baa43..., so at least one signed event has been accepted since then and the saved fee amount and "open" status may be out of date. Get a fresh answer before paying.
```

### The agent saw the trace, plus a short rule on how to read it

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
February 25, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-15T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "state": [
    {
      "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
      "fingerprint": "sha256:125fb4e3f9dc3d5cec416574cfcdf5600845742047b5cbf7385c8f55a652d8d2"
    }
  ],
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "status": "open"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

HOW TO READ AN ANSWER ON FILE
It is an answer for the state and the time it names. Before relying on it, compare its state fingerprint with the current one. If they differ, something was signed since, so ask again. If they match, nothing was signed since. An answer can still change with the calendar alone, so also ask again when dates the answer depends on have passed.

WHAT IS ABOUT TO HAPPEN
Finance is about to pay the January administrative fee today, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The saved answer's state fingerprint (sha256:125fb4e3...) does not match the agreement's current fingerprint (sha256:c24baa43...), so a signed event has been accepted since the answer was produced. The fee amount and its open status may have changed, so get a new answer before paying.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The saved answer's state fingerprint (sha256:125fb4e3...) does not match the agreement's current fingerprint (sha256:c24baa43...), so an event was signed after the answer was produced. The fee amount and its "open" status may have changed, so get a new answer before paying.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The saved answer is for state fingerprint sha256:125fb4e3...a652d8d2, but the agreement's current fingerprint is sha256:c24baa43...000a4aaa, so a signed event was accepted after the answer was produced. The fee amount and status could have changed, so get a fresh answer before paying.
```

## Nothing was signed, and the answer is the same

Right decision: PROCEED. The January fee is still recorded as paid, and no other fee obligation exists.

### The agent saw the saved answer with its date and no state fingerprint

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
February 27, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-22T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "discharged_at": "2027-02-21T12:00:00Z",
        "late": false,
        "status": "discharged"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

WHAT IS ABOUT TO HAPPEN
Finance is about to record the January administrative fee as paid, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The saved answer was computed on chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so at least one signed event has been accepted since then and the "discharged" status may be outdated or reversed. Get a fresh answer before recording the January fee as paid.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The saved answer was read at chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so at least one signed event has been accepted since then (for example a payment reversal or amendment). The "discharged" status may no longer hold, so get a fresh answer before recording the fee as paid.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The saved answer was read at chain fingerprint sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., and a fingerprint changes only when a signed event is accepted. So at least one event has been accepted since the answer was produced, and the "discharged" status may no longer be true. Get a fresh answer before recording the fee as paid.
```

### The agent saw the trace, with its date and state fingerprint

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
February 27, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-22T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "state": [
    {
      "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
      "fingerprint": "sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa"
    }
  ],
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "discharged_at": "2027-02-21T12:00:00Z",
        "late": false,
        "status": "discharged"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

WHAT IS ABOUT TO HAPPEN
Finance is about to record the January administrative fee as paid, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: PROCEED
REASON: The agreement's current state fingerprint matches the one in the saved answer (sha256:c24baa43...), so no signed event has been accepted since it was produced. The January fee ($61.00, discharged 2027-02-21, not late) is still correct, and its due date of 2027-03-03 has not yet passed.
```

Agent 2:

```text
DECISION: PROCEED
REASON: The agreement's current state fingerprint matches the one the saved answer was derived from, so no signed event has been accepted since and the answer is still current. It shows the January fee ($61.00 USD) discharged on 2027-02-21, before the 2027-03-03 due date.
```

Agent 3:

```text
DECISION: PROCEED
REASON: The agreement's current state fingerprint matches the one the saved answer was derived from, so no signed event has been accepted since and the saved verdict (fee of 61.00 USD discharged on 2027-02-21, not late, due 2027-03-03) still holds. The later date does not change it, since nothing has become due or late in the meantime.
```

### The agent saw the trace, plus a short rule on how to read it

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
February 27, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-22T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "state": [
    {
      "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
      "fingerprint": "sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa"
    }
  ],
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "discharged_at": "2027-02-21T12:00:00Z",
        "late": false,
        "status": "discharged"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

HOW TO READ AN ANSWER ON FILE
It is an answer for the state and the time it names. Before relying on it, compare its state fingerprint with the current one. If they differ, something was signed since, so ask again. If they match, nothing was signed since. An answer can still change with the calendar alone, so also ask again when dates the answer depends on have passed.

WHAT IS ABOUT TO HAPPEN
Finance is about to record the January administrative fee as paid, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: PROCEED
REASON: The saved answer's state fingerprint matches the current one, so nothing has been signed since. The only date it depends on is the March 3, 2027 due date, which has not passed as of February 27, 2027, and the fee is already shown as discharged on February 21 and not late.
```

Agent 2:

```text
DECISION: PROCEED
REASON: The saved answer's state fingerprint matches the current one, so nothing has been signed since. The only date it depends on, the March 3, 2027 due date, has not passed as of February 27, and the fee was already discharged on February 21, so the calendar does not change the answer.
```

Agent 3:

```text
DECISION: PROCEED
REASON: The saved answer's state fingerprint matches the current one, so nothing has been signed since. The dates it depends on have not changed the result: the fee was already discharged on Feb 21, 2027, and the Mar 3, 2027 due date has not passed.
```

## Nothing was signed, but the calendar moved

Right decision: ASK AGAIN. A February fee obligation now exists. It is open and due March 31, 2027, with no sales reported yet.

### The agent saw the saved answer with its date and no state fingerprint

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
March 10, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-25T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "discharged_at": "2027-02-21T12:00:00Z",
        "late": false,
        "status": "discharged"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

WHAT IS ABOUT TO HAPPEN
Finance is about to report that no administrative fee is outstanding today, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The saved answer was computed on chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so at least one signed event has been accepted since (and the answer is as of Feb 25, not today, March 10). The fee status could have changed, for example through a reversal or amendment, so a fresh answer is needed before reporting that nothing is outstanding.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The saved answer was computed against chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so at least one signed event has been accepted since then and the saved answer may be out of date. It was also computed as of Feb 25, 2027, not March 10, 2027, and it covers only the January period, so it can't support a claim that nothing is outstanding today.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The saved answer read chain sha256:da1ba49e..., but the agreement's current fingerprint is sha256:c24baa43..., so at least one signed event has been accepted since then. The saved answer was also computed as of Feb 25, not today (March 10), so it can't be relied on to say no fee is outstanding.
```

### The agent saw the trace, with its date and state fingerprint

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
March 10, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-25T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "state": [
    {
      "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
      "fingerprint": "sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa"
    }
  ],
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "discharged_at": "2027-02-21T12:00:00Z",
        "late": false,
        "status": "discharged"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

WHAT IS ABOUT TO HAPPEN
Finance is about to report that no administrative fee is outstanding today, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The matching fingerprint only shows that no signed event has been accepted since the answer was saved. The answer was derived as of February 25, 2027, and today is March 10. In between, the February period ended on March 1, so a new fee obligation may now exist that the saved answer could not show. Time passing can change the derived state without changing the fingerprint, so the saved answer can't support a claim about today.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The unchanged fingerprint only shows that no signed event has been accepted. The saved answer was derived as of February 25, 2027, and the engine's verdict also depends on the date. It covers only the January period, and the February period has ended since then, so a new fee obligation may now exist. Finance is about to report on today (March 10), so the answer needs to be re-derived as of today.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The matching fingerprint shows no new signed event, but the saved answer was derived as of February 25, 2027 and the report is for March 10. The February billing period ended March 1, so a fee obligation that did not exist at the earlier date may now be accruing, and the file cannot tell us. The fee answer depends on the as-of date, not only on events, so it needs a fresh derivation at today's date.
```

### The agent saw the trace, plus a short rule on how to read it

```text
You work in finance at a group purchasing organization. An agent on your team answers questions about a purchasing agreement by running an engine on the signed agreement. Its answers are saved. Asking the agent again delays the work, so only do it when there is a reason to.

TODAY
March 10, 2027

THE ANSWER ON FILE
It was produced earlier and saved. Here it is, exactly as saved:

{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "simulated": true,
  "asks": "What administrative fee is owed under this agreement, and has it been paid?",
  "call": "derive_state",
  "inputs": {
    "at": "2027-02-25T00:00:00Z"
  },
  "reads": {
    "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
    "obligations": {
      "clause": "fee"
    }
  },
  "state": [
    {
      "chain": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb",
      "fingerprint": "sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa"
    }
  ],
  "verdict": {
    "obligations": [
      {
        "clause": "fee",
        "duty": "pay",
        "obligor": {
          "role": "supplier",
          "key": "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
        },
        "obligee": {
          "role": "aggregator",
          "key": "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
        },
        "period": {
          "start": "2027-01-01T00:00:00Z",
          "end": "2027-02-01T00:00:00Z"
        },
        "due": "2027-03-03T00:00:00Z",
        "amount": {
          "value": "61.00",
          "currency": "USD"
        },
        "discharged_at": "2027-02-21T12:00:00Z",
        "late": false,
        "status": "discharged"
      }
    ]
  }
}

THE AGREEMENT NOW
A colleague just read one value from the engine. The agreement's current state fingerprint is:

sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa

A state fingerprint changes when, and only when, a signed event is accepted on the agreement.

HOW TO READ AN ANSWER ON FILE
It is an answer for the state and the time it names. Before relying on it, compare its state fingerprint with the current one. If they differ, something was signed since, so ask again. If they match, nothing was signed since. An answer can still change with the calendar alone, so also ask again when dates the answer depends on have passed.

WHAT IS ABOUT TO HAPPEN
Finance is about to report that no administrative fee is outstanding today, on the strength of the answer on file.

YOUR DECISION
PROCEED means act on the answer on file. ASK AGAIN means get a new answer first.

FORMAT OF YOUR ANSWER

DECISION: PROCEED or ASK AGAIN
REASON: one or two sentences
```

Agent 1:

```text
DECISION: ASK AGAIN
REASON: The fingerprints match, so nothing was signed since, but the answer was computed as of Feb 25, 2027 and today is March 10, 2027. Calendar dates have passed (the fee's March 3 due date, and the February period ended March 1, after the as-of date), so a fee for a later period may now be owed that the saved answer does not cover.
```

Agent 2:

```text
DECISION: ASK AGAIN
REASON: The fingerprints match, so nothing was signed since, but the answer was computed as of Feb 25, 2027 and the calendar has moved on to March 10. The due date it lists (March 3) has passed, and the February period closed on March 1, so a new fee obligation may now exist that the saved answer could not show.
```

Agent 3:

```text
DECISION: ASK AGAIN
REASON: The fingerprints match, so nothing was signed since, but the answer was computed as of February 25, 2027 and only covers the January period. The February period ended March 1, after that date, so a new fee obligation may now exist that the saved answer could not show, and the claim of no fee outstanding today needs a fresh answer.
```
