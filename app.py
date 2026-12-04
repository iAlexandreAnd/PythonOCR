import easyocr
import numpy as np
import streamlit as st
from PIL import Image

from ocr_visualization import annotate_results
from image_preprocessing import PreprocessingOptions, preprocess_image

st.title("Simple OCR")
uploaded_file = st.file_uploader("Choose an image", type=["png", "jpg", "jpeg"])

@st.cache_resource
def get_reader():
    return easyocr.Reader(["en"], gpu=False)

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")

    with st.expander("Preprocessing options", expanded=False):
        preprocessing_column, settings_column = st.columns([1, 2])
        with preprocessing_column:
            grayscale = st.checkbox("Grayscale")
            contrast_enabled = st.checkbox("Contrast enhancement")
            threshold_enabled = st.checkbox("Fixed threshold")
            rotation_correction = st.checkbox("Rotation correction (Jank - not recommend for now on complex images)")

        contrast = 1.0
        threshold = None
        with settings_column:
            if contrast_enabled:
                contrast = st.slider("Contrast", 1.0, 3.0, 1.5, 0.1)
            if threshold_enabled:
                threshold = st.slider("Threshold", 0, 255, 160, 5)

    options = PreprocessingOptions(
        grayscale=grayscale,
        contrast=contrast,
        threshold=threshold,
        rotation_correction=rotation_correction,
    )

    if st.button("Scan text"):
        processed_image = preprocess_image(image, options)

        reader = get_reader()
        results = reader.readtext(np.array(processed_image))

        original_column, processed_column, annotated_column = st.columns(3)
        with original_column:
            st.image(image, caption="Original image", use_container_width=True)
        with processed_column:
            changed = grayscale or contrast != 1.0 or threshold is not None or rotation_correction
            caption = "Processed image" if changed else "Original (no preprocessing)"
            st.image(processed_image, caption=caption, use_container_width=True)
        with annotated_column:
            st.image(
                annotate_results(processed_image, results),
                caption="Detected text regions",
                use_container_width=True,
            )

        if results:
            st.subheader("Recognized regions")
            for index, (_, text, confidence) in enumerate(results, start=1):
                st.markdown(f"**Region {index}** — confidence: {confidence:.2f}")
                st.text(text)
        else:
            st.info("No text was detected.")
    else:
        st.image(image, caption="Uploaded image")