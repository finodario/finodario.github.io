"""Simulatore didattico Enigma I: rotori I–II–III, riflettore B, senza spinotti."""
import argparse
from string import ascii_uppercase as ABC

WIRES = (
    "EKMFLGDQVZNTOWYHXUSPAIBRCJ",
    "AJDKSIRUXBLHWTMCQGZNPYFVOE",
    "BDFHJLCPRTXVZNYEIWGAKMUSQO",
)
FORWARD = tuple(tuple(map(ABC.index, w)) for w in WIRES)
REVERSE = tuple(tuple(w.index(n) for n in range(26)) for w in FORWARD)
REFLECTOR = tuple(map(ABC.index, "YRUHQSLDPXNGOKMIEBFZCWVJAT"))


def settings(value):
    value = value.strip().upper()
    if len(value) != 3 or any(c not in ABC for c in value):
        raise ValueError("Inserire tre lettere A–Z (esempio: AAA).")
    return [ABC.index(c) for c in value]


class Enigma:
    def __init__(self, start="AAA", rings="AAA"):
        self.pos = settings(start)
        self.rings = settings(rings)

    @property
    def windows(self):
        return "".join(ABC[n] for n in self.pos)

    def step(self):
        left, middle, right = self.pos
        middle_at_notch = middle == ABC.index("E")
        right_at_notch = right == ABC.index("V")
        self.pos = [(left + middle_at_notch) % 26,
                    (middle + (middle_at_notch or right_at_notch)) % 26,
                    (right + 1) % 26]

    def letter(self, c):
        self.step()
        x = ABC.index(c)
        offsets = [p - r for p, r in zip(self.pos, self.rings)]
        for i in (2, 1, 0):
            d = offsets[i]
            x = (FORWARD[i][(x + d) % 26] - d) % 26
        x = REFLECTOR[x]
        for i in (0, 1, 2):
            d = offsets[i]
            x = (REVERSE[i][(x + d) % 26] - d) % 26
        return ABC[x]

    def process(self, text):
        return "".join(self.letter(c.upper()) if c.isascii() and c.upper() in ABC else c
                       for c in text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", help="Testo da cifrare o decifrare")
    parser.add_argument("--start", default="AAA", help="Posizione iniziale dei rotori")
    parser.add_argument("--rings", default="AAA", help="Impostazione degli anelli")
    args = parser.parse_args()
    try:
        print(Enigma(args.start, args.rings).process(args.text))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
