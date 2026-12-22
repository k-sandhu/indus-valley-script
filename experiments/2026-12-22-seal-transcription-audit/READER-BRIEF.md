# Reading seal inscriptions from photographs

You are reading the signs on Indus seals from photographs, with a numbered chart of sign drawings. Your reading will later be compared with an existing transcription, so it has to come from the photographs alone. Open only the packet images and the chart sheets named in your assignment. Do not open, search or list any other file in the repository, and do not look for the seals' catalogue numbers or published readings.

## The images

Each packet shows one seal under a neutral label. Usually there are two views: an impression in clay, and a photograph of the seal itself flipped left to right so that both read the same way. Compare them, since light hides different strokes in each. The inscription is the row of signs, usually along the top edge above an animal. The animal, the stand or trough in front of it, and the animal's horn or tail are pictures and are not signs, even where a horn rises between two signs.

The six chart sheets show 713 numbered drawings in numerical order, with similar shapes near each other. Look at all six before you start and return to them for every sign. Many drawings differ by one stroke, such as a fish with or without a mark inside, a jar with or without small strokes, or a group of three short strokes against a group of three tall ones. Look for that detail.

## What to record

Read from left to right as the signs appear in the images. For each sign give up to three chart numbers, best first. Rules for what counts as one sign:

- Strokes that stand together as a group are one sign. The chart has separate numbers for short groups, tall groups and strokes in two rows.
- A shape with attached marks, or with small strokes enclosed in or around it, is one sign when the chart has a drawing of the whole combination. Otherwise record its parts as separate signs.
- If a sign is broken or worn, give your best numbers and mark it damaged. If nothing can be recognised, use `?`.

Write one JSON object per line to the output file named in your assignment, one line per seal, in this form:

{"label": "P001", "signs": [{"codes": ["817", "820"], "confidence": "high", "damaged": false, "note": ""}], "note": ""}

`confidence` is `high`, `medium` or `low` for the first number. Use three-digit numbers as strings. Use the notes for a doubt someone checking the photograph should know about, such as two strokes that could be a separate sign. Record what you see even when a sequence looks unusual.

Read each packet at full size, one at a time. When all are done, check that the file has one valid line for each label. Reply with the number of seals read, the labels you found hardest and why, in a few sentences.
