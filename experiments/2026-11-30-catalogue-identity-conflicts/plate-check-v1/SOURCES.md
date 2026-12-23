# Image sources and reproduction

The two audited entries are fixed in the parent package's local witness ledger. We tested each against its own Mackay photograph and the photographs of the competing FC entries. No image similarity score or inferred lettering was used.

The catalogue images come from Shah and Parpola's *Corpus of Indus Seals and Inscriptions. 2. Collections in Pakistan*, pp. 113 and 158. The excavation images come from Mackay's *Further Excavations at Mohenjo-daro*, vol. II, Plates LXXXV, LXXXVI, XCVIII and XCIX. The two earlier Mackay PDF acquisitions have 308 pages and the same plate pagination. The full-size image of Plate LXXXVI was acquired on 30 November 2026 from Internet Archive IIIF canvas 185. It is a higher-resolution image of the Plan A scan. [Internet Archive canvas image](https://iiif.archive.org/iiif/in.gov.ignca.9954$185/full/full/0/default.jpg)

The [crop script](render.py) records source locations, SHA-256 digests, PDF page indices and crop rectangles. The JPEG is 3,082,497 bytes and 4,781 × 6,796 pixels. Its logical path is `data/raw/2026-11-30-catalogue-identity-conflicts/plate-check-v1/mackay-page185-full.jpg`. Its physical path is `D:\projects\indus_valley_script\data\raw\2026-11-30-catalogue-identity-conflicts\plate-check-v1\mackay-page185-full.jpg`. Images and crops remain local.

Run with PyMuPDF and Pillow from the checkout root:

```text
python experiments/2026-11-30-catalogue-identity-conflicts/plate-check-v1/render.py
```

The command verifies the four source hashes and renders 13 labelled crops into the local evidence directory. A visual review can then apply the stated impression orientation and compare the reported features. The crop script preserves photographed scale ratios within a crop. The review uses relative positions and shape within the impressions because reproduction scales vary between publications.

The local `dispositions-v1.csv` in that directory records the two physical-identity decisions and the retained literal FC readings. Its SHA-256 is `12a700bbf788db035af4f2f6a65d7d0d36b547c93171454629fea481f917736c`. The plate decisions extend the earlier local witness ledger.
