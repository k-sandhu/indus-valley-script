# Choosing the drawing that fits a sign on a seal

Each sheet shows one Indus seal and a question about one place in its inscription. The seal usually appears twice: as an impression, and as a photograph of the seal flipped so that both read the same way. Under the photographs are the drawings of the signs on either side of that place, to help you find it. A grey square means the neighbour is uncertain or absent. Below them are lettered drawings.

Decide which lettered drawing best fits what the photographs show. Count signs from the left. A group of strokes standing together counts as one sign, and so does a shape with marks inside or attached to it. The animal, its horn and the stand in front of it are not signs. The position is a guide only: if the count seems to be off by one, use the neighbours to find the right place.

Look at the details that separate the drawings, such as the number of strokes, whether they are short or tall, a mark inside a shape, or an extra stroke on top. Compare both photographs, and enlarge the place when the drawings are close. Some sheets offer rows with different numbers of signs, or "no sign". Choose the row that divides the marks as the seal does.

Write one JSON object per line to the output file named in your assignment:

{"query": "Q001", "pick": "B", "confidence": "high", "note": ""}

`pick` is one letter, `none` when no drawing fits, or `cannot` when damage or the photograph's quality prevents a choice. `confidence` is `high`, `medium` or `low`. Use the note when a specialist should look at something. A sheet's drawings are in random order and several sheets may show the same seal, so judge each sheet by itself.
