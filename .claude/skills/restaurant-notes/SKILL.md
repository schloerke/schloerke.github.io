---
name: restaurant-notes
description: Use when Barret adds restaurants to the "Parents dinner" Google Maps list (the /parents/ page) and wants notes written for them, or asks to look up cuisine, price, or "good for" info for a restaurant there.
---

# Restaurant notes for /parents/

The Notes column on `parents/index.html` shows each place's note from the shared Google Maps list
"Parents dinner" (see the Parents section of `CLAUDE.md`). The notes live in Google, not in this repo.
You can't write to the list: research the notes, hand them to Barret to paste in, then refresh.

## Steps

1. Run `make parents` and find the places that need notes (an empty `note` in `parents/places.json`,
   or the ones Barret names).
2. Look each place up on the web (WebSearch). For more than 5 places, split them across parallel
   subagents, about 5 each, and give each the name and full address.
3. For each place, find:
   - **cuisine**: 1 to 3 words ("Sichuan Chinese", "NY-style pizza", "Southern brunch").
   - **price**: `$` to `$$$$`. Write a range (`$–$$`) when sources disagree.
   - **good for**: at most 5 words, taken from reviews or listings, not guessed
     ("good for groups", "kid friendly", "date night", "patio", "closes 2pm").
   - whether it is still open and the address matches.
4. Give Barret one line per place, ready to paste into the Google note:
   `Cuisine · $$ · good for`. Leave out any part you couldn't confirm. Keep his own words
   (e.g. "Grandma's favorite") when a note already exists.
5. After Barret says the list is updated, run `make parents` again and check the page.

## Where the info is

- Google Maps and Yelp block direct reads. Search results still show their data through:
  - MapQuest (shows Yelp's price and attributes like "good for groups"),
  - Restaurantji, AAA, Wanderlog.
- Local news covers openings and closings: FFXnow, Patch, Northern Virginia Magazine,
  Connection Newspapers, Arlington Magazine, RAMW.
- OpenStreetMap has cuisine but no price, misses about a third of these places, and can be
  wrong (it listed Ozzie's as Italian). Use it only to fill a gap.
- A chain's price often differs by branch. Make sure a source is about this address.

## Traps

- Names mislead: George's Steak N Things is a cheesesteak and sub shop, not a steakhouse.
- Breakfast places (First Watch, Another Broken Egg) close early afternoon. Say so, since the
  list is mostly for dinner.
- A "closed" label on MapQuest is often just the hour the page was saved, not a closure.
  Check a recent order page or news story first.
