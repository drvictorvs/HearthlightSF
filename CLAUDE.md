# Working on Hearthlight

- Before making or changing an icon, bar, badge, panel or any other picture, read [art/STYLE.md](art/STYLE.md) and look at [docs/icons.jpg](docs/icons.jpg). After a decision about the look, change STYLE.md in the same commit.
- README.md is for users and developers of the mod. Notes for whoever works on it go here or into STYLE.md.
- The repository is public: no personal paths or details, no files of the game or of other authors, no Franklin Gothic.
- Scripts run from a copy in `/work`, made by `./workspace.sh`. Edit here, then run it again.
- The game skips a second script block (DoABC tag) that has the name of an earlier one in the same movie, and the Flex compiler calls them all `frame1`. Run `menus/blocknames.py` after any step that adds a class. Ruffle reads both, so the bench leaves the second out by itself, as the game does (`bench/link.py`).
