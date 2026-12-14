"""Public student tests for the simplified, text-based Enigma simulator.

All rotor ring settings are fixed at A.  No third-party packages required.

Put this file next to enigma_starter_simplified.py and run:

    python -m unittest -v test_enigma_public_simplified.py

Tests intentionally import the STUDENT STARTER module, not the instructor
solution.  Tests will fail (usually with NotImplementedError) until the
corresponding TODOs in the starter file are completed.

These are development tests, not a complete assessment test suite.  Students
should also write their own tests for error handling and unusual inputs.
"""

import unittest

from enigma import (
    ALPHABET,
    REFLECTOR_B,
    ROTOR_SPECS,
    EnigmaMachine,
    Plugboard,
    Reflector,
    Rotor,
    make_machine,
)


ROTOR_I = "EKMFLGDQVZNTOWYHXUSPAIBRCJ"


class TestEnigmaPublic(unittest.TestCase):
    """Small, readable tests covering the project's main learning goals."""
    def test_reference_vectors(self):
        self.assertEqual(make_machine(positions="AAA").process_text("AAAAA"), "BDZGO")
        machine = make_machine(positions="AAA")
        self.assertEqual(machine.process_text("HELLO WORLD!"), "ILBDAAMTAZ")
        self.assertEqual(machine.positions, "AAK")

    def test_round_trip_with_plugboard_and_custom_order(self):
        settings = dict(positions="MCK", pairs=("AB", "CD", "EF"), order=("III", "I", "II"))
        plaintext = "ATTACKATDAWN"
        ciphertext = make_machine(**settings).process_text(plaintext)
        self.assertNotEqual(ciphertext, plaintext)
        self.assertEqual(make_machine(**settings).process_text(ciphertext), plaintext)

    def test_double_stepping_and_cycle_length(self):
        machine = make_machine(positions="ADU")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "ADV")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "AEW")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "BFX")

        # Full double-step cycle period is 26 * 25 * 26 = 16,900 steps
        cycle_machine = make_machine(positions="AAA")
        for _ in range(16900):
            cycle_machine.encipher_letter("A")
        self.assertEqual(cycle_machine.positions, "AAA")

    def test_rotor_forward_backward_inversion_all_positions(self):
        for name, (wiring, notch) in ROTOR_SPECS.items():
            rotor = Rotor(name, wiring, notch)
            for pos in ALPHABET:
                rotor.position = pos
                for signal in range(26):
                    self.assertEqual(rotor.backward(rotor.forward(signal)), signal)

    def test_nonletters_ignored_and_state_preserved(self):
        machine = make_machine(positions="AAA")
        self.assertEqual(machine.process_text("123 !@# \n\t"), "")
        self.assertEqual(machine.positions, "AAA")

        part1 = machine.process_text("HELLO, ")
        part2 = machine.process_text("WORLD! 2026")
        self.assertEqual(part1 + part2, "ILBDAAMTAZ")
        self.assertEqual(machine.positions, "AAK")

    def test_plugboard_validation_and_immutability(self):
        board = Plugboard(("dc", "ba"))
        self.assertEqual(board.pairs, ("AB", "CD"))
        self.assertIsInstance(board.pairs, tuple)
        self.assertEqual((board.swap(0), board.swap(1), board.swap(2), board.swap(3)), (1, 0, 3, 2))

        with self.assertRaises(ValueError):
            Plugboard(("AB", "BC")) # overlapping letter
        with self.assertRaises(ValueError):
            Plugboard(("AA",)) # self-mapped pair
        with self.assertRaises(ValueError):
            Plugboard(("AB", "CD", "EF", "GH", "IJ", "KL", "MN", "OP", "QR", "ST", "UV")) # >10 pairs

    def test_atomic_set_positions_and_validation(self):
        machine = make_machine(positions="ADU")
        with self.assertRaises(ValueError):
            machine.set_positions("A?Z")
        self.assertEqual(machine.positions, "ADU")

        with self.assertRaises(ValueError):
            machine.set_positions("AB")
        self.assertEqual(machine.positions, "ADU")

    def test_reflector_and_duplicate_rotor_validation(self):
        with self.assertRaises(ValueError):
            Reflector(ALPHABET) # self-mapped contacts
        with self.assertRaises(ValueError):
            # Non-reciprocal swap: A->B, B->C, C->A
            Reflector("BCA" + ALPHABET[3:])

        r1 = Rotor("I", *ROTOR_SPECS["I"])
        r1_dup = Rotor("I", *ROTOR_SPECS["I"])
        r2 = Rotor("II", *ROTOR_SPECS["II"])
        with self.assertRaises(ValueError):
            EnigmaMachine(r1, r1_dup, r2, Reflector(REFLECTOR_B), Plugboard())


if __name__ == "__main__":
    unittest.main()
