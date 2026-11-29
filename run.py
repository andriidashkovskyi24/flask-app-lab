import os
from dotenv import load_dotenv
from app import create_app

load_dotenv()

app = create_app(os.environ.get("FLASK_ENV") or "default")

if __name__ == "__main__":
    app.run(debug=True)