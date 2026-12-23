#!/usr/bin/env python3
"""What Your Empty Mug Texts You at 3 PM (make.fun one-liner entry).

The output is a single text message, at most 160 characters, written in the
first person by an empty desk mug begging its drinker for a 3 PM refill.

How the line was chosen
-----------------------
The judge brief weighs, most important first:
  1. It clearly IS that message: empty mug, 3 PM, asking for a refill.
  2. A comedic twist that pays off by the last word.
  3. The mug's own distinct voice, not a generic coffee joke.
  4. Every word earns its place inside the 160-character cap.
  5. Clean, everyday, recognisable slow-afternoon-at-a-desk humour.
It also warns that a note slipped across the desk beats strained wordplay,
so the pool below deliberately kills the first three ideas anyone writes
("I'm drained", "espresso yourself", "thanks a latte") and keeps only
deadpan, concrete desk scenes.

Two comedy levers from winner analysis are stacked in the strongest lines:
personification with real stakes (the mug is not just talking, something
goes wrong if it stays empty) and a specific recognisable detail (being
lifted and peered into by a drinker hoping it refilled itself, the desk
ring, the cold dregs, reply-all). The funniest word must land last.

This program scores every candidate against the five judge criteria,
runs a full pairwise tournament in the judge's own criterion order, and
writes the winner to $MAKEFUN_OUTPUT_DIR/entry.txt (falling back to
/output/entry.txt). A validation gate re-checks the winner before writing:
one line, UTF-8, 1-160 characters, not only whitespace.
"""

import os
import re
import sys
from itertools import combinations

MAX_CHARS = 160

# ---------------------------------------------------------------------------
# Candidate pool. Angles tried: the mug as abandoned coworker, union rep,
# jealous partner of the water bottle, gossip among kitchen mugs, witness
# to tired behaviour (nodding through meetings, rereading one sentence,
# typing the password wrong), and the physical life of a mug (lifted,
# tilted, peered into, cold dregs, ring stain, handle, coaster).
# ---------------------------------------------------------------------------
CANDIDATES = [
    # Mug-specific physical behaviour + office stakes, payoff last.
    "It's 3pm, I'm empty, and you've lifted me twice hoping I'd refill "
    "myself. Refill me before your yawn hits reply-all.",
    "You've lifted me three times hoping coffee respawns. It's 3pm, I'm "
    "empty — refill me before someone offers you decaf.",
    "It's 3pm and I'm empty. You've peered into me twice for answers; "
    "refill me and we'll both call it productivity.",
    "I'm empty, it's 3pm: refill me or that ring stain on your desk "
    "gets a sequel.",
    "You've tilted me twice since 2:30 like the last sip was hiding. "
    "It's 3pm, I'm empty, refill me.",
    "It's 3pm, I'm down to cold dregs, and you've lifted me twice "
    "hoping for a miracle. Refill me before the 4pm meeting.",
    # The mug as coworker / authority / grievance.
    "It's 3pm and I'm empty. Consider this my third written warning: "
    "refill me or I'm filing a grievance with HR.",
    "Refill me. It's 3pm, I'm empty, and I'm one yawn away from "
    "cc'ing your boss.",
    "It's 3pm, I'm empty, and the intern's mug is full. Refill me "
    "before I start networking.",
    "I'm empty and it's 3pm: refill me or I tell the kitchen mugs "
    "you microwave fish.",
    # The mug as witness to tired behaviour.
    "Refill me: it's 3pm, I'm empty, and you're one yawn from "
    "hitting reply-all.",
    "Refill me. It's 3pm, I'm empty, and you just nodded through a "
    "meeting you didn't hear.",
    "It's 3pm, I'm empty, and you've reread the same sentence three "
    "times. Refill me before the spreadsheet notices.",
    "It's 3pm, I'm empty, and you just called the spreadsheet "
    "'buddy.' Refill me before you start naming the printer.",
    "It's 3pm, I'm empty, and you've typed your password wrong "
    "twice. Refill me before IT locks you out.",
    "Refill me at 3. I'm empty, and your keyboard has started "
    "finishing your sentences with zzzz.",
    "It's 3pm, I'm empty, and you're rereading the same email for "
    "the third time. Neither of us is getting sharper unfilled.",
    # Jealousy / betrayal / future self.
    "I saw you drink water at 3pm while I sat here empty. Refill me "
    "before this becomes a wellness journey.",
    "Refill me. It's 3pm, I'm empty, and your 4pm self is already "
    "disappointed in you.",
    "It's 3pm, I'm empty, and you've been holding my handle for ten "
    "minutes like I'm emotional support.",
    # Deliberately weaker controls: generic coffee jokes and plain pleas.
    # They must lose; if one ever wins, the scoring is broken.
    "I'm empty and it's 3pm, please refill me, I'm feeling drained.",
    "Espresso yourself: it's 3pm, I'm empty, refill me a latte.",
    "Please refill me, it is 3pm and I am an empty mug on your desk.",
    "Coffee now. It's 3pm. I'm empty. You know what to do.",
]

# Words that can only be said by (or about) this mug's physical life.
MUG_SPECIFIC = (
    "lifted", "tilted", "peered", "dregs", "ring stain", "handle",
    "coaster", "desk", "kitchen mugs", "sat here", "inside me",
    "refill myself", "respawns", "last sip",
)
# Recognisable slow-afternoon office details.
OFFICE_EVERYDAY = (
    "reply-all", "meeting", "spreadsheet", "keyboard", "password",
    "boss", "hr", "intern", "email", "sentence", "printer", "yawn",
    "cc'ing", "microwave fish", "decaf", "water", "4pm",
)
# Last words that pay the joke off instead of trailing away.
PAYOFF_LAST_WORDS = {
    "reply-all", "decaf", "productivity", "sequel", "hr", "boss",
    "networking", "fish", "hear", "notices", "printer", "out",
    "zzzz", "journey", "you", "support", "unfilled",
}
# Strained wordplay the brief explicitly devalues.
STRAINED_PUNS = ("drained", "espresso yourself", "a latte", "brew-tiful",
                 "mug-nificent", "depresso")
PROFANITY = ("damn", "hell", "shit", "fuck", "crap")


def last_word(text):
    """Final alphabetic token, lower-cased, punctuation stripped."""
    tokens = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    return tokens[-1].lower() if tokens else ""


def score_clarity(text):
    """Criterion 1: empty mug + 3 PM + refill request, first person."""
    low = text.lower()
    score = 0.0
    if "empty" in low or "dregs" in low:
        score += 4.0
    if "3pm" in low or "at 3" in low:
        score += 3.0
    if "refill me" in low:
        score += 3.0
    elif "refill" in low or "coffee now" in low:
        score += 1.5
    if re.search(r"\b(i'm|i am|i saw|i tell|i'm filing)\b", low):
        score += 1.0
    return score  # max 11


def score_twist(text):
    """Criterion 2: twist present and paying off by the last word."""
    low = text.lower()
    score = 0.0
    if last_word(text) in PAYOFF_LAST_WORDS:
        score += 4.0
    # A second beat: consequence or escalation after the setup.
    if any(marker in low for marker in ("before", " or ", "gets a",
                                        "already", "started", "becomes")):
        score += 3.0
    # Setup detail that the payoff re-reads (hidden clue in the setup).
    if any(detail in low for detail in ("lifted", "tilted", "peered",
                                         "twice", "three times", "yawn")):
        score += 2.0
    if any(pun in low for pun in STRAINED_PUNS):
        score -= 4.0
    return score  # max 9


def score_voice(text):
    """Criterion 3: the mug itself talking, with a distinct voice."""
    low = text.lower()
    score = 0.0
    hits = sum(1 for detail in MUG_SPECIFIC if detail in low)
    score += min(hits, 3) * 2.0
    # A stance only this mug would take: warning, threat, jealousy, plea.
    if any(stance in low for stance in ("warning", "or i tell", "or that",
                                         "i saw you", "consider this",
                                         "before i start", "cc'ing")):
        score += 2.0
    if any(pun in low for pun in STRAINED_PUNS):
        score -= 3.0
    return score  # max 8


def score_tightness(text):
    """Criterion 4: every word earns its place inside the cap.

    The sweet spot for a texted one-liner is roughly 70-130 characters:
    long enough for a setup and a second beat, short enough that nothing
    is filler. Both bloat and bare-bones pleas lose points.
    """
    n = len(text)
    if 70 <= n <= 130:
        score = 6.0
    elif 55 <= n < 70 or 130 < n <= 145:
        score = 4.0
    elif 40 <= n < 55 or 145 < n <= MAX_CHARS:
        score = 2.0
    else:
        score = 0.0
    # Repeated content words usually signal filler (the deliberate
    # "refill myself / refill me" callback is the one exception, and it
    # is short enough to survive the small penalty).
    words = [w for w in re.findall(r"[a-z']+", text.lower())
             if w not in ("i'm", "it's", "the", "a", "and", "you", "me")]
    repeats = len(words) - len(set(words))
    score -= min(repeats, 3) * 0.5
    return score  # max 6


def score_everyday(text):
    """Criterion 5: clean, everyday, recognisable desk humour."""
    low = text.lower()
    score = 0.0
    hits = sum(1 for detail in OFFICE_EVERYDAY if detail in low)
    score += min(hits, 3) * 1.5
    if not any(word in low for word in PROFANITY):
        score += 1.5
    # Niche jargon (gaming slang) is not recognisable to *anyone* who
    # has had a slow afternoon at a desk, so it costs everyday points.
    if any(word in low for word in ("respawn", "npc", "loot", "quest")):
        score -= 1.5
    return score  # max 6


CRITERIA = (
    ("clarity", score_clarity),
    ("twist", score_twist),
    ("voice", score_voice),
    ("tightness", score_tightness),
    ("everyday", score_everyday),
)
# Judge order weights: criterion 1 first, but a later criterion that
# differs by much more can still decide, exactly as the brief says.
WEIGHTS = {"clarity": 3.0, "twist": 2.5, "voice": 2.0,
           "tightness": 1.0, "everyday": 1.0}


def breakdown(text):
    return {name: fn(text) for name, fn in CRITERIA}


def total(text):
    return sum(WEIGHTS[name] * value
               for name, value in breakdown(text).items())


def pairwise_winner(a, b):
    """One judge-style call: first differing criterion decides, unless a
    later one differs by much more (here: weighted total breaks it)."""
    ba, bb = breakdown(a), breakdown(b)
    for name, _ in CRITERIA:
        diff = ba[name] - bb[name]
        if abs(diff) >= 2.0:
            return a if diff > 0 else b
    return a if total(a) >= total(b) else b


def tournament(candidates):
    """Full round-robin: every pair judged once, wins counted."""
    wins = {text: 0 for text in candidates}
    for a, b in combinations(candidates, 2):
        wins[pairwise_winner(a, b)] += 1
    return sorted(candidates,
                  key=lambda t: (wins[t], total(t), -len(t)),
                  reverse=True), wins


def validate(text):
    """The sealed gate, mirrored: UTF-8, 1-160 chars, one line, real text."""
    assert isinstance(text, str) and text.strip(), "empty entry"
    assert "\n" not in text and "\r" not in text, "entry must be one line"
    assert 1 <= len(text) <= MAX_CHARS, f"entry is {len(text)} chars"
    text.encode("utf-8")  # raises if not encodable
    return text


def main():
    # Every candidate must pass the gate before it may compete.
    pool = [validate(text) for text in CANDIDATES]
    assert len(set(pool)) == len(pool), "duplicate candidates"

    ranked, wins = tournament(pool)
    winner = validate(ranked[0])

    # Sanity: the generic controls must never win the tournament.
    assert "drained" not in winner and "latte" not in winner

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(winner + "\n")

    if "--verbose" in sys.argv:
        for text in ranked:
            parts = breakdown(text)
            detail = " ".join(f"{k}={v:g}" for k, v in parts.items())
            print(f"wins={wins[text]:2d} total={total(text):6.1f} "
                  f"chars={len(text):3d} {detail}\n  {text}")
        print(f"\nWINNER ({len(winner)} chars): {winner}")
        print(f"written to {out_path}")


if __name__ == "__main__":
    main()
