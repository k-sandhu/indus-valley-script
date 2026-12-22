# Amendment 1: catalogue captions left in 17 packets

22 December 2026, after the protocol was frozen and before any reader opened a sampled packet.

The caption rule in [prepare.py](prepare.py) missed the printed catalogue number on photographs of 17 of the 200 sampled seals. We found them by a text search of the packets and by viewing the bottom edge of all 392 photographs. For S096 the image index points to a strip that shows three captioned views, so its impression is now the first view alone, which its caption names as the sampled seal. [caption-cuts.json](caption-cuts.json) lists the 20 affected photographs and where each was cut. The other 183 packets are unchanged from the first build.

The seals, their labels and their order are the same as in the first build. The readers use `sample-packets-v4`. The new hash of `prepare.py` and the hash of the cut list are in [AMENDMENT-1.sha256](AMENDMENT-1.sha256). While preparing the packets the coordinator saw the photographs and the catalogue numbers, and opened no recorded text of a sampled seal.
