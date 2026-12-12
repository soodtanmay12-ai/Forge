Forge regression tests (Playwright, Python). They serve a folder over localhost and run Forge in headless Chromium.
  pip install playwright && playwright install chromium
  python3 tests/regression.py <folder-with-index.html> 8701
  python3 tests/regression_extra.py <folder-with-index.html> 8702
Pass the folder of the build you want to test. Run them against the old version too to see which checks it fails.
  python3 tests/v74_bodyfat.py 8721     (v74: body-fat equations vs independent calc, backup validation, timeline, edge cases; serves its own folder)
  python3 tests/v75_sets.py 8731        (v75: add or remove a set, Why N sets panel, full versus short session)
  python3 tests/v76_food.py 8741        (v76: food table and dishes, log, custom meals, session editor, swipe dismiss; serves its own folder)
