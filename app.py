import easyocr
import numpy as np
import streamlit as st
from PIL import Image

from image_preprocessing import PreprocessingOptions, preprocess_image
from ocr_languages import SUPPORTED_LANGUAGES
from ocr_visualization import annotate_results
from pdf_processing import render_pdf_pages

st.title("Simple OCR")
uploaded_files = st.file_uploader(
    "Choose images or PDFs",
    type=["png", "jpg", "jpeg", "pdf"],
    accept_multiple_files=True,
)

selected_languages = st.multiselect(
    "OCR languages",
    options=tuple(SUPPORTED_LANGUAGES),
    default=["en"],
    format_func=lambda code: f"{SUPPORTED_LANGUAGES[code]} ({code})",
)
language_description = ", ".join(
    f"{SUPPORTED_LANGUAGES[code]} ({code})" for code in selected_languages
)
st.caption(f"Languages used for recognition: {language_description or 'none selected'}")

@st.cache_resource
def get_reader(languages: tuple[str, ...]):
    return easyocr.Reader(list(languages), gpu=False)

if uploaded_files:
    preview_file = uploaded_files[0]
    if preview_file.name.casefold().endswith(".pdf"):
        preview_result = render_pdf_pages(preview_file.getvalue())
        if preview_result.error:
            st.error(preview_result.error)
        elif preview_result.pages and preview_result.pages[0].image:
            image = preview_result.pages[0].image
        else:
            image = None
    else:
        image = Image.open(preview_file).convert("RGB")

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

    if st.button("Scan text", disabled=not selected_languages):
        reader = get_reader(tuple(selected_languages))
        progress = st.progress(0.0, text="Starting OCR...")
        completed_items = 0
        total_items = len(uploaded_files)

        for file_index, uploaded_file in enumerate(uploaded_files, start=1):
            progress.text(f"Processing {uploaded_file.name} ({file_index}/{total_items})")
            #PDF --  Start
            if uploaded_file.name.casefold().endswith(".pdf"):
                document = render_pdf_pages(uploaded_file.getvalue())
                if document.error:
                    st.error(f"{uploaded_file.name}: {document.error}")
                    completed_items += 1
                    progress.progress(completed_items / total_items)
                    continue

                st.subheader(uploaded_file.name)
                if not document.pages:
                    st.warning("The PDF contains no pages.")

                for page in document.pages:
                    if page.error:
                        st.error(f"{uploaded_file.name} - page {page.page_number}: {page.error}")
                        continue

                    if page.image is None:
                        st.error(
                            f"{uploaded_file.name} - page {page.page_number}: "
                            "No image was returned."
                        )
                        continue

                    processed_image = preprocess_image(page.image, options)
                    try:
                        results = reader.readtext(np.array(processed_image))
                    except Exception as exc:
                        st.error(
                            f"{uploaded_file.name} - page {page.page_number}: "
                            f"Could not run OCR: {exc}"
                        )
                        continue
                    st.markdown(f"**Page {page.page_number}**")
                    original_column, processed_column, annotated_column = st.columns(3)
                    with original_column:
                        st.image(page.image, caption="Original page", use_container_width=True)
                    with processed_column:
                        changed = grayscale or contrast != 1.0 or threshold is not None or rotation_correction
                        caption = "Processed page" if changed else "Original (no preprocessing)"
                        st.image(processed_image, caption=caption, use_container_width=True)
                    with annotated_column:
                        st.image(
                            annotate_results(processed_image, results),
                            caption="Detected text regions",
                            use_container_width=True,
                        )

                    if results:
                        for region_index, (_, text, confidence) in enumerate(results, start=1):
                            st.markdown(
                                f"Region {region_index} — confidence: {confidence:.2f}"
                            )
                            st.text(text)
                    else:
                        st.info("No text was detected.")
            #PDF --  END
            else:
                try:
                    image = Image.open(uploaded_file).convert("RGB")
                    processed_image = preprocess_image(image, options)
                    results = reader.readtext(np.array(processed_image))
                    st.subheader(uploaded_file.name)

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
                        for region_index, (_, text, confidence) in enumerate(results, start=1):
                            st.markdown(
                                f"Region {region_index} — confidence: {confidence:.2f}"
                            )
                            st.text(text)
                    else:
                        st.info("No text was detected.")
                except Exception as exc:
                    st.error(f"{uploaded_file.name}: Could not process image: {exc}")

            completed_items += 1
            progress.progress(completed_items / total_items)

        progress.progress(1.0, text="OCR complete")
    elif image is not None:
        st.image(image, caption="Uploaded image")