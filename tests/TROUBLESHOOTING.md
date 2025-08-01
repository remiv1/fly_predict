# Troubleshooting Tests

## Common Issues and Solutions

### Issue: Missing dependencies

**Error:** `ModuleNotFoundError: No module named 'pandas'`

**Solution:**
```bash
# Install test dependencies
pip install -r tests/requirements-tests.txt

# Or install manually:
pip install pandas numpy pyarrow requests python-dotenv openmeteo-requests retry-requests requests-cache pyspark kagglehub
```

### Issue: Import error in functions/__init__.py

**Error:** `cannot import name 'makefile' from 'os'`

**Solution:** This has been fixed. The `makefile` function was replaced with proper file creation using `open()`.

### Issue: Missing data directory

**Error:** `TypeError: expected str, bytes or os.PathLike object, not NoneType`

**Solution:** The data directory is automatically created when needed. If you encounter this, run:
```bash
mkdir -p data
touch data/__init__.py
```

### Issue: Virtual environment not found (shell scripts)

**Error:** `Environnement virtuel non trouvé`

**Solution:** The run_tests.sh script now falls back to global Python if no virtual environment is found. No action needed.

### Issue: PySpark/Spark dependencies

**Error:** `ModuleNotFoundError: No module named 'pyspark'`

**Solution:**
```bash
pip install pyspark pyarrow
```

### Issue: Tests run but show errors

1. **Check your Python version:** Tests require Python 3.8+
2. **Verify all dependencies:** Run `python -c "import pandas, numpy, pyspark, pyarrow, requests"` 
3. **Check data directory:** Ensure `data/__init__.py` exists
4. **Run individual tests:** Use `python -m unittest tests.test_functions_time_weather -v` to isolate issues

### Issue: Permission denied on shell scripts

**Error:** `Permission denied: ./run_tests.sh`

**Solution:**
```bash
chmod +x run_tests.sh
./run_tests.sh
```

### Issue: Tests pass but take too long

The PySpark tests may be slow on first run due to Spark initialization. This is normal.

## Getting Help

If you encounter other issues:
1. Check that all dependencies from `tests/requirements-tests.txt` are installed
2. Verify your Python version is 3.8+
3. Make sure you're in the project root directory
4. Check that the `data/` directory exists and contains `__init__.py`

## Test Commands Summary

```bash
# Quick test (recommended)
python tests/run_tests.py

# With pytest
python -m pytest tests/ -v

# With shell script (Linux/Mac)
./run_tests.sh

# Individual test
python -m unittest tests.test_functions_time_weather -v
```