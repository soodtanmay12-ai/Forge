Forge regression tests (Playwright, Python). They serve a folder over localhost and run Forge in headless Chromium.
  pip install playwright && playwright install chromium
  python3 tests/regression.py <folder-with-index.html> 8701
  python3 tests/regression_extra.py <folder-with-index.html> 8702
Pass the folder of the build you want to test. Run them against the old version too to see which checks it fails.
