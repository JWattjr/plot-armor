# Wikipedia fixtures

Saved wikitext is from English Wikipedia and is shared under the Creative Commons Attribution-ShareAlike license applicable to Wikipedia text. Each episode fixture has an adjacent JSON file containing its exact permanent revision ID, timestamp and source URL. Research fixtures were fetched on October 18, 2026 through the English Wikipedia revisions API; they are research inputs, not consensus proof or authoritative snapshots of the application.

Sources: Ozymandias (Breaking Bad), Felina (disambiguation, not used by tests), The Mountain and the Viper, War (TV series), VisionQuest and List of Grey's Anatomy episodes. All authors are credited in the linked Wikipedia revision histories. Plot Armor's displayed quotations remain short, attributed and linked to the exact oldid revision.

The Fan Theories parser fixtures pin Game of Thrones seasons 6 and 8, Scrubs (2026 TV series), and War (TV series). Their adjacent JSON files record the original Wikipedia revision and source link, plus the cutoff and timestamp when captured through a cutoff lookup. The saved files preserve the raw responses. The contract hashes the first 65,000 decoded characters, which the tests reproduce.

The five `got-*-first-*` fixtures were saved during the December 2026 release. Each pins the earliest revision with a matching, non-empty episode summary inside the Resolver's seven-day evidence window. The release runner checks the saved text before staking and checks the finalized revision, digest, and quote before claiming proof.

`abbott-s6-1389510312` pins the pre-air season schedule for the optional Abbott Elementary live case. ABC separately lists “Parents” on 9 December 2026.
