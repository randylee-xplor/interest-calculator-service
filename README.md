# Xplor Credit Card Interest Calculator

A Python implementation of the Credit Card Interest Calculator challenge.

This application models people, wallets, and credit cards, and calculates interest at multiple levels of aggregation.

## Quick Start

Python >= 3.10

```bash
# Download required dependency
python3 -m pip install -r requirements.txt

# Run all tests
python3 -m unittest discover test

# Print the three scenario reports
python3 main.py

# Run dev server on http://localhost:5000
python3 controller.py
```

Endpoints
POST /interest/person        — report for a single person
POST /interest/people        — batch report for multiple people
GET  /interest/card-types    — list all valid card_type values

Request body shape for POST /interest/person
```json
{
  "name": "Alice",
  "wallets": [
    {
      "name": "Wallet 1",
      "cards": [
        {"name": "Visa Card", "card_type": "VISA", "balance": "100.00"},
        {"name": "Mastercard Card",   "card_type": "MASTERCARD", "balance": 100.00}
      ]
    }
  ]
}
```

/interest/person response body shape
```json
{
  "person_name": "Alice",
  "total_interest": "15.00",
  "wallets": [
    {
      "cards": [
        {
          "balance": "100.00",
          "card_name": "Visa Card",
          "card_type": "Visa",
          "interest": "10.00"
        },
        {
          "balance": "100.00",
          "card_name": "Mastercard Card",
          "card_type": "Mastercard",
          "interest": "5.00"
        }
      ],
      "wallet_name": "Wallet 1",
      "wallet_total_interest": "15.00"
    }
  ]
}
```

Request body shape for POST /interest/people
```json
[
  {
    "name": "Alice",
    "wallets": [
      {
        "name": "Wallet 1",
        "cards": [
          { "name": "Visa Card", "card_type": "VISA", "balance": "100.00" },
          { "name": "Discover Card", "card_type": "DISCOVER", "balance": "100.00" }
        ]
      },
      {
        "name": "Wallet 2",
        "cards": [
          { "name": "Mastercard Card", "card_type": "MASTERCARD", "balance": "100.00" }
        ]
      }
    ]
  },
  {
    "name": "Bob",
    "wallets": [
      {
        "name": "Wallet 1",
        "cards": [
          { "name": "Visa Card", "card_type": "VISA", "balance": "100.00" },
          { "name": "Mastercard Card", "card_type": "MASTERCARD", "balance": "100.00" },
          { "name": "Discover Card", "card_type": "DISCOVER", "balance": "100.00" }
        ]
      }
    ]
  }
]
```

/interest/people response body shape
```json
[
  {
    "person_name": "Alice",
    "total_interest": "16.00",
    "wallets": [
      {
        "cards": [
          {
            "balance": "100.00",
            "card_name": "Visa Card",
            "card_type": "Visa",
            "interest": "10.00"
          },
          {
            "balance": "100.00",
            "card_name": "Discover Card",
            "card_type": "Discover",
            "interest": "1.00"
          }
        ],
        "wallet_name": "Wallet 1",
        "wallet_total_interest": "11.00"
      },
      {
        "cards": [
          {
            "balance": "100.00",
            "card_name": "Mastercard Card",
            "card_type": "Mastercard",
            "interest": "5.00"
          }
        ],
        "wallet_name": "Wallet 2",
        "wallet_total_interest": "5.00"
      }
    ]
  },
  {
    "person_name": "Bob",
    "total_interest": "16.00",
    "wallets": [
      {
        "cards": [
          {
            "balance": "100.00",
            "card_name": "Visa Card",
            "card_type": "Visa",
            "interest": "10.00"
          },
          {
            "balance": "100.00",
            "card_name": "Mastercard Card",
            "card_type": "Mastercard",
            "interest": "5.00"
          },
          {
            "balance": "100.00",
            "card_name": "Discover Card",
            "card_type": "Discover",
            "interest": "1.00"
          }
        ],
        "wallet_name": "Wallet 1",
        "wallet_total_interest": "16.00"
      }
    ]
  }
]
```

GET /interest/card-types response body shape 
```json
[
  "VISA",
  "MASTERCARD",
  "DISCOVER"
]
```
Notes
- card_type is case-insensitive ("visa", "VISA", and "Visa" all work).
  Use GET /interest/card-types to retrieve all valid values at runtime.
- balance accepts either a JSON string ("100.00") or a JSON number (100.00).
  Strings are preferred to avoid JSON floating-point representation issues
  (e.g. use "99.99" rather than 99.99).