# Integration tests for the Flask controller.
#
# These tests use Flask's built-in test client so no running server is needed.
# Every public route and every meaningful error path is covered.

import unittest
from decimal import Decimal
from controller import app

def _person(name="Alice", wallets=None):
    # Minimal valid person dict.
    if wallets is None:
        wallets = [_wallet()]
    return {"name": name, "wallets": wallets}


def _wallet(name="Main Wallet", cards=None):
    if cards is None:
        cards = [_card()]
    return {"name": name, "cards": cards}


def _card(name="Visa Card", card_type="VISA", balance="100.00"):
    return {"name": name, "card_type": card_type, "balance": balance}


class ControllerTestCase(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.client = app.test_client()

class TestHealth(ControllerTestCase):

    def test_returns_200(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)

    def test_returns_ok_status(self):
        r = self.client.get("/health")
        self.assertEqual(r.get_json(), {"status": "ok"})

class TestCardTypes(ControllerTestCase):

    def test_returns_200(self):
        r = self.client.get("/interest/card-types")
        self.assertEqual(r.status_code, 200)

    def test_returns_list(self):
        r = self.client.get("/interest/card-types")
        self.assertIsInstance(r.get_json(), list)

    def test_contains_all_three_types(self):
        r = self.client.get("/interest/card-types")
        self.assertEqual(set(r.get_json()), {"VISA", "MASTERCARD", "DISCOVER"})

class TestInterestForPersonValid(ControllerTestCase):

    def _post(self, body):
        return self.client.post("/interest/person", json=body)

    def test_returns_200_for_valid_request(self):
        r = self._post(_person())
        self.assertEqual(r.status_code, 200)

    def test_response_contains_person_name(self):
        r = self._post(_person(name="Alice"))
        self.assertEqual(r.get_json()["person_name"], "Alice")

    def test_visa_interest_on_100_balance(self):
        body = _person(wallets=[_wallet(cards=[_card("V", "VISA", "100.00")])])
        data = self._post(body).get_json()
        self.assertEqual(data["wallets"][0]["cards"][0]["interest"], "10.00")

    def test_mastercard_interest_on_100_balance(self):
        body = _person(wallets=[_wallet(cards=[_card("M", "MASTERCARD", "100.00")])])
        data = self._post(body).get_json()
        self.assertEqual(data["wallets"][0]["cards"][0]["interest"], "5.00")

    def test_discover_interest_on_100_balance(self):
        body = _person(wallets=[_wallet(cards=[_card("D", "DISCOVER", "100.00")])])
        data = self._post(body).get_json()
        self.assertEqual(data["wallets"][0]["cards"][0]["interest"], "1.00")

    def test_total_interest_sums_across_wallets(self):
        # Two wallets with one Visa ($100) each → $20 total
        wallets = [
            _wallet("W1", [_card("V1", "VISA", "100.00")]),
            _wallet("W2", [_card("V2", "VISA", "100.00")]),
        ]
        data = self._post(_person(wallets=wallets)).get_json()
        self.assertEqual(Decimal(data["total_interest"]), Decimal("20.00"))

    def test_person_with_no_wallets_returns_zero_interest(self):
        data = self._post(_person(wallets=[])).get_json()
        self.assertEqual(Decimal(data["total_interest"]), Decimal("0"))

    def test_balance_as_json_number_is_accepted(self):
        body = _person(wallets=[_wallet(cards=[_card("V", "VISA", 100.00)])])
        r = self._post(body)
        self.assertEqual(r.status_code, 200)

    def test_card_type_is_case_insensitive(self):
        for variant in ("visa", "Visa", "VISA"):
            with self.subTest(variant=variant):
                body = _person(wallets=[_wallet(cards=[_card("V", variant, "100.00")])])
                self.assertEqual(self._post(body).status_code, 200)

    def test_response_wallet_name_matches_input(self):
        body = _person(wallets=[_wallet(name="My Wallet")])
        data = self._post(body).get_json()
        self.assertEqual(data["wallets"][0]["wallet_name"], "My Wallet")

class TestInterestForPersonErrors(ControllerTestCase):

    def _post(self, body=None, raw=None):
        if raw is not None:
            return self.client.post(
                "/interest/person",
                data=raw,
                content_type="application/json",
            )
        return self.client.post("/interest/person", json=body)

    def test_non_json_body_returns_400(self):
        r = self.client.post(
            "/interest/person", data="not json", content_type="text/plain"
        )
        self.assertEqual(r.status_code, 400)

    def test_missing_person_name_returns_422(self):
        r = self._post({"wallets": []})
        self.assertEqual(r.status_code, 422)
        self.assertIn("name", r.get_json()["error"])

    def test_missing_wallet_name_returns_422(self):
        body = {"name": "Alice", "wallets": [{"cards": []}]}
        r = self._post(body)
        self.assertEqual(r.status_code, 422)

    def test_bad_card_type_returns_422(self):
        body = _person(wallets=[_wallet(cards=[_card(card_type="AMEX")])])
        r = self._post(body)
        self.assertEqual(r.status_code, 422)
        self.assertIn("AMEX", r.get_json()["error"])

    def test_negative_balance_returns_422(self):
        body = _person(wallets=[_wallet(cards=[_card(balance="-0.01")])])
        r = self._post(body)
        self.assertEqual(r.status_code, 422)

    def test_non_numeric_balance_returns_422(self):
        body = _person(wallets=[_wallet(cards=[_card(balance="abc")])])
        r = self._post(body)
        self.assertEqual(r.status_code, 422)

    def test_missing_card_balance_returns_422(self):
        body = {"name": "Alice", "wallets": [
            {"name": "W", "cards": [{"name": "C", "card_type": "VISA"}]}
        ]}
        r = self._post(body)
        self.assertEqual(r.status_code, 422)

    def test_missing_card_name_returns_422(self):
        body = {"name": "Alice", "wallets": [
            {"name": "W", "cards": [{"card_type": "VISA", "balance": "100"}]}
        ]}
        r = self._post(body)
        self.assertEqual(r.status_code, 422)

    def test_error_response_has_error_key(self):
        r = self._post({"wallets": []})
        self.assertIn("error", r.get_json())

class TestInterestForPeopleValid(ControllerTestCase):

    def _post(self, body):
        return self.client.post("/interest/people", json=body)

    def test_returns_200_for_valid_batch(self):
        r = self._post([_person("Alice"), _person("Bob")])
        self.assertEqual(r.status_code, 200)

    def test_returns_list_with_correct_length(self):
        data = self._post([_person("Alice"), _person("Bob")]).get_json()
        self.assertEqual(len(data), 2)

    def test_person_names_are_preserved(self):
        data = self._post([_person("Alice"), _person("Bob")]).get_json()
        names = {r["person_name"] for r in data}
        self.assertEqual(names, {"Alice", "Bob"})

    def test_empty_array_returns_empty_list(self):
        data = self._post([]).get_json()
        self.assertEqual(data, [])

    def test_single_element_batch(self):
        data = self._post([_person("Carol")]).get_json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["person_name"], "Carol")

class TestInterestForPeopleErrors(ControllerTestCase):

    def _post(self, body=None, raw=None, content_type="application/json"):
        if raw is not None:
            return self.client.post(
                "/interest/people", data=raw, content_type=content_type
            )
        return self.client.post("/interest/people", json=body)

    def test_non_array_body_returns_400(self):
        r = self._post(_person())   # object, not array
        self.assertEqual(r.status_code, 400)

    def test_non_json_body_returns_400(self):
        r = self._post(raw="not json", content_type="text/plain")
        self.assertEqual(r.status_code, 400)

    def test_bad_card_type_in_batch_returns_422(self):
        bad = _person(wallets=[_wallet(cards=[_card(card_type="AMEX")])])
        r = self._post([_person("Alice"), bad])
        self.assertEqual(r.status_code, 422)

    def test_error_message_indicates_which_person_index_failed(self):
        bad = _person(wallets=[_wallet(cards=[_card(card_type="AMEX")])])
        r = self._post([_person("Alice"), bad])
        self.assertIn("index 1", r.get_json()["error"])

    def test_missing_name_in_batch_returns_422(self):
        r = self._post([{"wallets": []}])
        self.assertEqual(r.status_code, 422)


class TestMiscRoutes(ControllerTestCase):

    def test_unknown_route_returns_404(self):
        r = self.client.get("/does-not-exist")
        self.assertEqual(r.status_code, 404)

    def test_get_on_post_only_route_returns_405(self):
        r = self.client.get("/interest/person")
        self.assertEqual(r.status_code, 405)


if __name__ == "__main__":
    unittest.main()
