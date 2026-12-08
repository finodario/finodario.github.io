import unittest
from enigma import Enigma


class EnigmaTest(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(Enigma().process("AAAAA"), "BDZGO")

    def test_double_step(self):
        machine = Enigma("ADU")
        sequence = []
        for _ in range(4):
            machine.step()
            sequence.append(machine.windows)
        self.assertEqual(sequence, ["ADV", "AEW", "BFX", "BFY"])

    def test_roundtrip(self):
        text = "ENIGMA: CIAO, È L’ORA!"
        cipher = Enigma("ETN", "BCD").process(text)
        self.assertEqual(Enigma("ETN", "BCD").process(cipher), text)

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            Enigma("A4A")


if __name__ == "__main__":
    unittest.main()
