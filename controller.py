# REST API controller for the Credit Card Interest Calculator.

from decimal import Decimal, InvalidOperation
from flask import Flask, jsonify, request

from src.card_type import CardType
from src.credit_card import CreditCard
from src.wallet import Wallet
from src.person import Person
from src.interest_calculator_service import InterestCalculatorService

app = Flask(__name__)
service = InterestCalculatorService()

# Convert a raw JSON value (string or number) to a Decimal balance.
def _parse_balance(raw, card_name: str) -> Decimal:
 
    if not isinstance(raw, (str, int, float)):
        raise ValueError(
            f"balance for card '{card_name}' must be a number or numeric string, "
            f"got {type(raw).__name__}."
        )
    try:
        return Decimal(str(raw))
    except InvalidOperation:
        raise ValueError(f"Invalid balance '{raw}' for card '{card_name}'.")

# Build a Person domain object from a plain dict. Raises ValueError on bad input.
def _parse_person(data: dict) -> Person:
    if "name" not in data:
        raise ValueError("Person is missing required field 'name'.")

    person = Person(data["name"])

    for w_idx, w_data in enumerate(data.get("wallets", [])):
        if "name" not in w_data:
            raise ValueError(f"Wallet at index {w_idx} is missing required field 'name'.")

        wallet = Wallet(w_data["name"])

        for c_idx, c_data in enumerate(w_data.get("cards", [])):
            for required_field in ("name", "card_type", "balance"):
                if required_field not in c_data:
                    raise ValueError(
                        f"Card at wallets[{w_idx}].cards[{c_idx}] is missing "
                        f"required field '{required_field}'."
                    )

            try:
                card_type = CardType[c_data["card_type"].upper()]
            except KeyError:
                valid = [ct.name for ct in CardType]
                raise ValueError(
                    f"Unknown card_type '{c_data['card_type']}'. Valid values: {valid}."
                )

            balance = _parse_balance(c_data["balance"], c_data["name"])
            wallet.add_card(CreditCard(name=c_data["name"], card_type=card_type, balance=balance))

        person.add_wallet(wallet)

    return person

# Output serialisation
def _serialize_report(report) -> dict:
    return {
        "person_name": report.person_name,
        "total_interest": f"{report.total_interest:.2f}",
        "wallets": [
            {
                "wallet_name": wr.wallet_name,
                "wallet_total_interest": f"{wr.total_interest:.2f}",
                "cards": [
                    {
                        "card_name": cr.card_name,
                        "card_type": cr.card_type,
                        "balance": f"{cr.balance:.2f}",
                        "interest": f"{cr.interest:.2f}",
                    }
                    for cr in wr.card_reports
                ],
            }
            for wr in report.wallet_reports
        ],
    }

# Routes
@app.get("/interest/card-types")
def card_types():
    """Return all valid card_type values accepted by the API."""
    return jsonify([ct.name for ct in CardType]), 200

# Calculate interest for a single person.
#
# Expects a JSON object matching the person schema.
# Returns 400 for non-JSON bodies, 422 for validation errors.
@app.post("/interest/person")
def interest_for_person():
    """Calculate interest for a single person."""
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    try:
        person = _parse_person(data)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422

    report = service.report_for_person(person)
    return jsonify(_serialize_report(report)), 200

# Calculate interest for a batch of people.
#
# Expects a JSON array of person objects.
# Returns 400 for non-JSON or non-array bodies, 422 for validation errors.
@app.post("/interest/people")
def interest_for_people():
    """Calculate interest for a batch of people."""
    data = request.get_json(silent=True)
    if not isinstance(data, list):
        return jsonify({"error": "Request body must be a JSON array of person objects."}), 400

    people = []
    for idx, item in enumerate(data):
        try:
            people.append(_parse_person(item))
        except ValueError as exc:
            return jsonify({"error": f"Person at index {idx}: {exc}"}), 422

    reports = service.report_for_people(people)
    return jsonify([_serialize_report(r) for r in reports]), 200

# Health check
@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200

# Error handlers
@app.errorhandler(404)
def not_found(_):
    return jsonify({"error": "Endpoint not found."}), 404

@app.errorhandler(405)
def method_not_allowed(_):
    return jsonify({"error": "Method not allowed."}), 405

if __name__ == "__main__":
    app.run(debug=True)

