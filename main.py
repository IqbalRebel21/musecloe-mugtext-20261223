#!/usr/bin/env python3
"""What Your Empty Mug Texts You at 3 PM (make.fun one-liner entry).

The output is a single text message, at most 160 characters, written in the
first person by an empty desk mug begging its drinker for a 3 PM refill.

Why this pool replaced the previous one
---------------------------------------
The first submitted line (the mug being lifted twice, ending on an office
yawn joke) ranked 1106 of 1467 in round 2, far outside the 5 paid places.
That angle was the obvious one: tired human, generic office consequence.
This pool deliberately abandons it -- no lifted/tilted mug, no yawn, no
reply-all, and none of the strained coffee puns ("drained", "a latte",
"espresso yourself") the brief devalues.

The new angles are things only this mug can say or fear:
  * its physical fate if it stays empty (filled with pens, borrowed for
    soup, demoted to a loose-change jar);
  * the slogan printed on it turning into a lie;
  * secrets it witnessed from the desk (the email typed, deleted, then
    typed angrier; the decaf nobody confessed to);
  * relationship drama (downgraded to "just coworkers", called by a full
    name, replaced by the water bottle or the new intern);
  * envy of the other desk objects that did get topped up today (phone,
    laptop, stapler, office plant);
  * deadpan ultimatums and texting-native threats (the group chat, a
    calendar invite that becomes a meeting if declined).

The judge brief weighs, most important first:
  1. It clearly IS that message: empty mug, 3 PM, asking for a refill.
  2. A comedic twist that pays off by the last word.
  3. The mug's own distinct voice, not a generic coffee joke.
  4. Every word earns its place inside the 160-character cap.
  5. Clean, everyday, recognisable slow-afternoon-at-a-desk humour.

This program scores every candidate against those five criteria, runs a
full pairwise tournament in the judge's own criterion order, and writes
the winner to $MAKEFUN_OUTPUT_DIR/entry.txt (falling back to
/output/entry.txt). A validation gate re-checks the winner before writing:
one line, UTF-8, 1-160 characters, not only whitespace.
"""

import os
import re
import sys
from itertools import combinations

MAX_CHARS = 160

# ---------------------------------------------------------------------------
# Candidate pool, grouped by angle. Every line front-loads the premise
# (3pm + empty + refill me) so criterion 1 is settled in the first read,
# then spends its remaining words on one specific image whose funniest
# word lands last.
# ---------------------------------------------------------------------------
CANDIDATES = [
    # The mug's physical fate if it stays empty: the wrong refill.
    "It's 3pm and I'm empty. Refill me before someone fills me with "
    "pens and calls it organizing.",
    "It's 3pm, I'm empty. Refill me before I become the desk's "
    "loose-change jar.",
    "Refill me before a coworker borrows me for soup. It's 3pm, I'm "
    "empty, and I have standards.",
    "It's 3pm, I'm empty. Refill me or I accept my fate as a pen "
    "holder.",
    # The slogan printed on the mug turning into a lie.
    "Refill me: it's 3pm, I'm empty, and 'World's Best Boss' printed "
    "on me is starting to feel like perjury.",
    "It's 3pm, I'm empty. Refill me or I turn my 'You Got This' side "
    "toward the wall.",
    # Secrets the mug witnessed from the desk.
    "It's 3pm, I'm empty. Refill me and I'll forget the email you "
    "typed, deleted, then typed angrier.",
    "It's 3pm, I'm empty. Refill me or I tell everyone you've been "
    "drinking decaf since Tuesday.",
    "It's 3pm, I'm empty. Refill me or I describe your posture to "
    "the group chat.",
    # Relationship drama with its drinker.
    "You check your phone every minute and me never. It's 3pm, I'm "
    "empty — refill me or we're just coworkers.",
    "It's 3pm, I'm empty. Refill me or I start calling you by your "
    "full name.",
    "Refill me or I let the new intern adopt me. It's 3pm, I'm "
    "empty, and they still believe in mornings.",
    "It's 3pm, I'm empty, and your water bottle has been smug all "
    "afternoon. Refill me and restore order.",
    "Three sips ago you called me essential. It's 3pm, I'm empty — "
    "refill me or update my job title.",
    # Envy of desk objects that did get topped up today.
    "Your phone is charging, your laptop is charging, it's 3pm and "
    "I'm empty. Refill me — I'm the only one here with feelings.",
    "Even the stapler got refilled this week. It's 3pm, I'm empty — "
    "refill me before I start envying office supplies.",
    "The office plant got watered today. It's 3pm, I'm empty — "
    "refill me before I start envying a fern.",
    # Deadpan ultimatums, texting-native and office-native.
    "You left me on read at 2:47. It's 3pm, I'm empty — refill me "
    "or this goes to the group chat.",
    "I've booked 3pm in your calendar: refill me, I'm empty. "
    "Decline it and it becomes a meeting.",
    "It's 3pm, I'm empty. Refill me — I'm your only action item "
    "with a handle.",
    "You've been venting at me all day. It's 3pm, I'm empty — "
    "refill me; therapy isn't free.",
    "It's 3pm, I'm empty, and you're negotiating with a vending "
    "machine. Refill me, we have history.",
    # Deliberately weaker controls: plain pleas with no twist. They must
    # lose; if one ever wins, the scoring is broken.
    "Please refill me, it is 3pm and I am an empty mug on your desk.",
    "Coffee now. It's 3pm. I'm empty. You know what to do.",
]

# Things only this mug's physical life can supply: its fate, its printed
# slogan, its handle, what gets put inside it.
MUG_SPECIFIC = (
    "pens", "fills me", "pen holder", "loose-change", "soup",
    "printed on me", "side toward", "handle", "water bottle",
    "adopt me", "job title", "sips ago",
)
# Recognisable slow-afternoon desk details.
DESK_EVERYDAY = (
    "organizing", "pens", "desk", "coworker", "boss", "email",
    "group chat", "phone", "intern", "stapler", "office supplies",
    "office plant", "calendar", "meeting", "action item", "posture",
    "vending machine", "decaf", "charging", "laptop", "coworkers",
)
# Last words that pay the joke off instead of trailing away.
PAYOFF_LAST_WORDS = {
    "organizing", "jar", "standards", "holder", "perjury", "wall",
    "angrier", "tuesday", "chat", "coworkers", "name", "mornings",
    "order", "title", "feelings", "supplies", "fern", "meeting",
    "handle", "free", "history",
}
# Setup details the payoff re-reads (the hidden clue in the first half).
SETUP_DETAILS = (
    "pens", "loose-change", "soup", "printed on me", "you got this",
    "typed", "decaf", "posture", "phone", "full name", "intern",
    "water bottle", "essential", "charging", "stapler", "plant",
    "on read", "calendar", "action item", "venting", "vending",
)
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
    if "empty" in low:
        score += 4.0
    if "3pm" in low:
        score += 3.0
    if "refill me" in low:
        score += 3.0
    elif "refill" in low or "coffee now" in low:
        score += 1.5
    if re.search(r"\b(i'm|i am|i turn|i tell|i describe|i start|i let|"
                 r"i've|i become|i accept)\b", low):
        score += 1.0
    return score  # max 11


def score_twist(text):
    """Criterion 2: twist present and paying off by the last word."""
    low = text.lower()
    score = 0.0
    if last_word(text) in PAYOFF_LAST_WORDS:
        score += 4.0
    # A second beat: consequence, bargain or escalation after the setup.
    if any(marker in low for marker in ("before", " or ", "and i'll",
                                        "decline", "becomes",
                                        "starting to feel")):
        score += 3.0
    # A specific setup detail that the payoff re-reads.
    if any(detail in low for detail in SETUP_DETAILS):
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
    # A stance only this mug would take: fearing its fate, blackmailing
    # with a witnessed secret, or downgrading the relationship.
    if any(stance in low for stance in ("before someone", "before i",
                                        "or i ", "i'll forget",
                                        "or we're", "i turn",
                                        "i've booked", "adopt me")):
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
    # Repeated content words usually signal filler.
    words = [w for w in re.findall(r"[a-z']+", text.lower())
             if w not in ("i'm", "it's", "the", "a", "and", "you", "me")]
    repeats = len(words) - len(set(words))
    score -= min(repeats, 3) * 0.5
    return score  # max 6


def score_everyday(text):
    """Criterion 5: clean, everyday, recognisable desk humour."""
    low = text.lower()
    score = 0.0
    hits = sum(1 for detail in DESK_EVERYDAY if detail in low)
    score += min(hits, 3) * 1.5
    if not any(word in low for word in PROFANITY):
        score += 1.5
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

    # Sanity: no strained coffee pun may ever win the tournament.
    assert not any(pun in winner.lower() for pun in STRAINED_PUNS)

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
