The engine's state for May 20, 2027 (`derive_state`): status, term, and every duty whose period has ended.

```json
{
 "at": "2027-05-20T00:00:00Z",
 "chains": [
  {
   "label": "Master agreement (hypothetical)",
   "status": "active",
   "window": {
    "start": "2027-01-01T00:00:00Z",
    "end": "2028-01-01T00:00:00Z"
   },
   "state_fingerprint": "sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa",
   "obligations": [
    {
     "clause": "reporting",
     "duty": "report",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-01-01T00:00:00Z",
      "end": "2027-02-01T00:00:00Z"
     },
     "due": "2027-02-16T00:00:00Z",
     "status": "discharged",
     "discharged_at": "2027-02-10T12:00:00Z",
     "late": false
    },
    {
     "clause": "reporting",
     "duty": "report",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-02-01T00:00:00Z",
      "end": "2027-03-01T00:00:00Z"
     },
     "due": "2027-03-16T00:00:00Z",
     "status": "discharged",
     "discharged_at": "2027-03-10T12:00:00Z",
     "late": false
    },
    {
     "clause": "reporting",
     "duty": "report",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-03-01T00:00:00Z",
      "end": "2027-04-01T00:00:00Z"
     },
     "due": "2027-04-16T00:00:00Z",
     "status": "discharged",
     "discharged_at": "2027-04-10T12:00:00Z",
     "late": false
    },
    {
     "clause": "reporting",
     "duty": "report",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-04-01T00:00:00Z",
      "end": "2027-05-01T00:00:00Z"
     },
     "due": "2027-05-16T00:00:00Z",
     "status": "overdue"
    },
    {
     "clause": "fee",
     "duty": "pay",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-01-01T00:00:00Z",
      "end": "2027-02-01T00:00:00Z"
     },
     "due": "2027-03-03T00:00:00Z",
     "status": "discharged",
     "amount": {
      "value": "61.00",
      "currency": "USD"
     },
     "discharged_at": "2027-02-21T12:00:00Z",
     "late": false
    },
    {
     "clause": "fee",
     "duty": "pay",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-02-01T00:00:00Z",
      "end": "2027-03-01T00:00:00Z"
     },
     "due": "2027-03-31T00:00:00Z",
     "status": "discharged",
     "amount": {
      "value": "62.13",
      "currency": "USD"
     },
     "discharged_at": "2027-03-26T12:00:00Z",
     "late": false
    },
    {
     "clause": "fee",
     "duty": "pay",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-03-01T00:00:00Z",
      "end": "2027-04-01T00:00:00Z"
     },
     "due": "2027-05-01T00:00:00Z",
     "status": "overdue",
     "amount": {
      "value": "66.43",
      "currency": "USD"
     }
    },
    {
     "clause": "fee",
     "duty": "pay",
     "from": "supplier",
     "to": "aggregator",
     "period": {
      "start": "2027-04-01T00:00:00Z",
      "end": "2027-05-01T00:00:00Z"
     },
     "due": "2027-05-31T00:00:00Z",
     "status": "open",
     "amount": "no base reported yet"
    }
   ]
  },
  {
   "label": "Participation of Hypothetical Community Hospital",
   "status": "active",
   "window": {
    "start": "2027-01-05T00:00:00Z",
    "end": "2028-01-01T00:00:00Z"
   },
   "state_fingerprint": "sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76",
   "obligations": [
    {
     "clause": "disclosure",
     "duty": "disclose",
     "from": "aggregator",
     "to": "member",
     "period": {
      "start": "2027-01-05T00:00:00Z",
      "end": "2027-04-05T00:00:00Z"
     },
     "due": "2027-05-05T00:00:00Z",
     "status": "discharged",
     "discharged_at": "2027-04-20T12:00:00Z",
     "late": false
    }
   ]
  },
  {
   "label": "Participation of Sample Regional Clinic",
   "status": "active",
   "window": {
    "start": "2027-01-11T00:00:00Z",
    "end": "2028-01-01T00:00:00Z"
   },
   "state_fingerprint": "sha256:09df870d2c837a9a08982ebac880a8906156f033c13d5eca1e9314f7b303ca39",
   "obligations": [
    {
     "clause": "disclosure",
     "duty": "disclose",
     "from": "aggregator",
     "to": "member",
     "period": {
      "start": "2027-01-11T00:00:00Z",
      "end": "2027-04-11T00:00:00Z"
     },
     "due": "2027-05-11T00:00:00Z",
     "status": "overdue"
    }
   ]
  }
 ]
}
```
