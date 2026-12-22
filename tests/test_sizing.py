import unittest

from trading_bot_ema9.sizing import calculate_contracts, calculate_notional


class SizingTest(unittest.TestCase):
    def test_full_equity_with_leverage_two(self) -> None:
        self.assertEqual(calculate_notional(1000, 100, 2), 2000)
        self.assertEqual(calculate_contracts(1000, 100, 1, 100, 2), 20)

    def test_contract_size_is_included(self) -> None:
        self.assertEqual(calculate_contracts(1000, 100, 0.1, 100, 2), 200)

    def test_invalid_equity_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            calculate_notional(0, 100, 2)


if __name__ == "__main__":
    unittest.main()
