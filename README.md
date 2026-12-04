# PythonOCR

## Project layout

- `app.py` is the Streamlit application.
- `ocr_basic.py` provides the command-line OCR utility.
- `ocr_visualization.py` contains image annotation helpers.
- `evaluation/` contains the OCR evaluation code and sample set.
- `tests/` contains unit tests.
- `docs/` contains the implementation plan and development notes.

## Local development

Install the dependencies and run the unit tests from the project root:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests
```

Start the app locally with:

```powershell
streamlit run app.py
```

## Run with Docker

Build the image from the project root:

```powershell
docker build -t pythonocr .
```

Start the Streamlit server:

```powershell
docker run --rm -p 8501:8501 pythonocr
```

Open [http://localhost:8501](http://localhost:8501). The first OCR request
downloads EasyOCR's model files, so it needs network access and may take longer
than subsequent requests.
