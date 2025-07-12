from src import data    # type: ignore  # noqa: F401
from src import models  # type: ignore  # noqa: F401
from app import app

if __name__ == "__main__":
    app.run(debug=True)
