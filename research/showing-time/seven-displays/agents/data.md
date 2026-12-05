The agreements as data: each clause, its Term and its parameters. Today is May 20, 2027.

```json
{
 "today": "2027-05-20T00:00:00Z",
 "agreements": [
  {
   "label": "Master agreement (hypothetical)",
   "parties": {
    "aggregator": "Hypothetical Health Purchasing Alliance",
    "supplier": "Example Medical Supply Co."
   },
   "clauses": [
    {
     "n": "term",
     "term": "UP:Renewing-Term",
     "params": {
      "end": "2028-01-01T00:00:00Z",
      "max_renewals": 2,
      "optout_notice": {
       "count": 90,
       "unit": "day"
      },
      "optout_roles": [
       "aggregator",
       "supplier"
      ],
      "renewal_period": {
       "count": 1,
       "unit": "year"
      },
      "start": "2027-01-01T00:00:00Z"
     }
    },
    {
     "n": "reporting",
     "term": "UP:Sales-Reporting",
     "params": {
      "due": {
       "count": 15,
       "unit": "day"
      },
      "period": {
       "count": 1,
       "unit": "month"
      },
      "recipient": "aggregator",
      "reporter": "supplier"
     }
    },
    {
     "n": "fee",
     "term": "UP:Admin-Fee",
     "params": {
      "due": {
       "count": 30,
       "unit": "day"
      },
      "payee": "aggregator",
      "payer": "supplier",
      "period": {
       "count": 1,
       "unit": "month"
      },
      "rate": "0.02",
      "report_clause": "reporting",
      "rounding": {
       "mode": "half-even",
       "scale": 2
      }
     }
    },
    {
     "n": "audit",
     "term": "UP:Audit",
     "params": {
      "auditee": "supplier",
      "auditor": "aggregator",
      "max_requests": 1,
      "per": {
       "count": 1,
       "unit": "year"
      },
      "response": {
       "count": 30,
       "unit": "day"
      }
     }
    },
    {
     "n": "exit",
     "term": "UP:Termination-Convenience",
     "params": {
      "holders": [
       "aggregator",
       "supplier"
      ],
      "notice": {
       "count": 90,
       "unit": "day"
      }
     }
    },
    {
     "n": "notices",
     "term": "UP:Notices",
     "params": {}
    }
   ]
  },
  {
   "label": "Participation of Hypothetical Community Hospital",
   "parties": {
    "aggregator": "Hypothetical Health Purchasing Alliance",
    "member": "Hypothetical Community Hospital",
    "supplier": "Example Medical Supply Co."
   },
   "clauses": [
    {
     "n": "participation",
     "term": "UP:Participation",
     "params": {
      "parent": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb"
     }
    },
    {
     "n": "tier",
     "term": "UP:Tier-Selection",
     "params": {
      "effective": "on-ack",
      "initial": "C",
      "tiers_clause": "tiers"
     }
    },
    {
     "n": "term",
     "term": "UP:Fixed-Term",
     "params": {
      "end": "2028-01-01T00:00:00Z",
      "start": "2027-01-05T00:00:00Z"
     }
    },
    {
     "n": "disclosure",
     "term": "UP:Fee-Disclosure",
     "params": {
      "due": {
       "count": 30,
       "unit": "day"
      },
      "period": {
       "count": 1,
       "unit": "quarter"
      }
     }
    },
    {
     "n": "exit",
     "term": "UP:Termination-Convenience",
     "params": {
      "holders": [
       "member"
      ],
      "notice": {
       "count": 30,
       "unit": "day"
      }
     }
    },
    {
     "n": "notices",
     "term": "UP:Notices",
     "params": {}
    }
   ]
  },
  {
   "label": "Participation of Sample Regional Clinic",
   "parties": {
    "aggregator": "Hypothetical Health Purchasing Alliance",
    "member": "Sample Regional Clinic",
    "supplier": "Example Medical Supply Co."
   },
   "clauses": [
    {
     "n": "participation",
     "term": "UP:Participation",
     "params": {
      "parent": "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb"
     }
    },
    {
     "n": "tier",
     "term": "UP:Tier-Selection",
     "params": {
      "effective": "on-ack",
      "initial": "C",
      "tiers_clause": "tiers"
     }
    },
    {
     "n": "term",
     "term": "UP:Fixed-Term",
     "params": {
      "end": "2028-01-01T00:00:00Z",
      "start": "2027-01-11T00:00:00Z"
     }
    },
    {
     "n": "disclosure",
     "term": "UP:Fee-Disclosure",
     "params": {
      "due": {
       "count": 30,
       "unit": "day"
      },
      "period": {
       "count": 1,
       "unit": "quarter"
      }
     }
    },
    {
     "n": "exit",
     "term": "UP:Termination-Convenience",
     "params": {
      "holders": [
       "member"
      ],
      "notice": {
       "count": 30,
       "unit": "day"
      }
     }
    },
    {
     "n": "notices",
     "term": "UP:Notices",
     "params": {}
    }
   ]
  }
 ]
}
```
