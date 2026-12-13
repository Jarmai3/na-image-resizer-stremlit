import streamlit as st
from PIL import Image, ImageOps
from io import BytesIO

st.set_page_config(
    page_title="NA Image Resizer",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ NA-Tech Labs Image Resizer")
st.write("Resize your images easily, quickly and offline.")

uploaded_file = st.file_uploader(
    "Upload your image",
    type=["jpg", "jpeg", "png", "webp"]
)

if uploaded_file:
    original = Image.open(uploaded_file)
    original = ImageOps.exif_transpose(original)

    original_width, original_height = original.size

    st.subheader("Original Image")

    col1, col2 = st.columns(2)

    with col1:
        st.image(original, use_container_width=True)

    with col2:
        st.write("### Image Information")
        st.write(f"Width: {original_width}px")
        st.write(f"Height: {original_height}px")
        st.write(f"Format: {original.format}")
        st.write(f"Mode: {original.mode}")

    st.divider()

    st.subheader("Resize Settings")

    preset = st.selectbox(
        "Choose a size preset",
        [
            "Custom",
            "Passport (600 × 600)",
            "Profile Picture (500 × 500)",
            "Instagram Post (1080 × 1080)",
            "Instagram Portrait (1080 × 1350)",
            "HD (1920 × 1080)",
            "Thumbnail (1280 × 720)"
        ]
    )

    presets = {
        "Passport (600 × 600)": (600, 600),
        "Profile Picture (500 × 500)": (500, 500),
        "Instagram Post (1080 × 1080)": (1080, 1080),
        "Instagram Portrait (1080 × 1350)": (1080, 1350),
        "HD (1920 × 1080)": (1920, 1080),
        "Thumbnail (1280 × 720)": (1280, 720)
    }

    default_width, default_height = presets.get(
        preset, (original_width, original_height)
    )

    col3, col4 = st.columns(2)

    with col3:
        width = st.number_input(
            "Width (pixels)",
            min_value=1,
            max_value=10000,
            value=default_width
        )

    with col4:
        height = st.number_input(
            "Height (pixels)",
            min_value=1,
            max_value=10000,
            value=default_height
        )

    keep_ratio = st.checkbox(
        "Maintain original aspect ratio",
        value=True
    )

    if st.button("Resize Image", type="primary"):
        if keep_ratio:
            resized = ImageOps.contain(
                original,
                (int(width), int(height)),
                method=Image.Resampling.LANCZOS
            )
        else:
            resized = original.resize(
                (int(width), int(height)),
                Image.Resampling.LANCZOS
            )

        st.session_state["resized_image"] = resized

    if "resized_image" in st.session_state:
        resized = st.session_state["resized_image"]

        st.divider()
        st.subheader("Resized Image")

        col5, col6 = st.columns(2)

        with col5:
            st.image(resized, use_container_width=True)

        with col6:
            st.write("### New Image Information")
            st.write(f"Width: {resized.width}px")
            st.write(f"Height: {resized.height}px")

        output_format = st.selectbox(
            "Download format",
            ["PNG", "JPEG", "WEBP"]
        )

        output = BytesIO()

        if output_format == "JPEG":
            if resized.mode in ("RGBA", "LA", "P"):
                resized = resized.convert("RGBA")
                background = Image.new(
                    "RGB", resized.size, "white"
                )
                background.paste(
                    resized, mask=resized.getchannel("A")
                )
                resized = background
            else:
                resized = resized.convert("RGB")

        resized.save(output, format=output_format)

        st.download_button(
            label="⬇️ Download Resized Image",
            data=output.getvalue(),
            file_name=f"resized_image.{output_format.lower()}",
            mime=f"image/{output_format.lower()}",
            type="primary"
        )