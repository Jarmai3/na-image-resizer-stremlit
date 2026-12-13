
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError
from io import BytesIO
import math

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NA Image Compressor",
    page_icon="🖼️",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

.header {
    background: linear-gradient(120deg, #172554, #2563eb);
    padding: 30px;
    border-radius: 15px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
}

.header h1 {
    color: white;
}

.header p {
    color: #dbeafe;
}

.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    width: 100%;
    height: 45px;
    font-weight: bold;
}

.success-box {
    background: #dcfce7;
    padding: 15px;
    border-radius: 10px;
    color: #166534;
}

.warning-box {
    background: #fef3c7;
    padding: 15px;
    border-radius: 10px;
    color: #92400e;
}

.footer {
    text-align: center;
    color: gray;
    padding: 25px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def format_size(size):
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MB"

    return f"{size / 1024:.2f} KB"


def get_mime_type(image_format):
    return {
        "JPEG": "image/jpeg",
        "PNG": "image/png",
        "WEBP": "image/webp"
    }[image_format]


def encode_image(image, output_format, quality=85):

    buffer = BytesIO()

    if output_format == "JPEG":

        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGBA")

            background = Image.new(
                "RGB",
                image.size,
                "white"
            )

            background.paste(
                image,
                mask=image.getchannel("A")
            )

            image = background

        else:
            image = image.convert("RGB")

        image.save(
            buffer,
            format="JPEG",
            quality=quality,
            optimize=True,
            progressive=True
        )

    elif output_format == "WEBP":

        image.save(
            buffer,
            format="WEBP",
            quality=quality,
            method=6
        )

    elif output_format == "PNG":

        image.save(
            buffer,
            format="PNG",
            optimize=True,
            compress_level=9
        )

    return buffer.getvalue()


# ==========================================
# JPEG AND WEBP COMPRESSION
# ==========================================

def compress_lossy(image, output_format, target_bytes):

    low = 1
    high = 95

    best_data = None
    best_quality = None

    while low <= high:

        quality = (low + high) // 2

        data = encode_image(
            image,
            output_format,
            quality
        )

        if len(data) <= target_bytes:

            best_data = data
            best_quality = quality

            low = quality + 1

        else:
            high = quality - 1

    if best_data is None:

        best_quality = 1

        best_data = encode_image(
            image,
            output_format,
            best_quality
        )

    return best_data, best_quality


# ==========================================
# PNG COMPRESSION
# ==========================================

def compress_png(image, target_bytes):

    normal_data = encode_image(image, "PNG")

    if len(normal_data) <= target_bytes:
        return normal_data, "Lossless PNG optimization"

    color_levels = [
        256, 224, 192, 160, 128,
        96, 64, 48, 32, 16, 8, 4, 2
    ]

    best_data = normal_data
    best_colors = None

    for colors in color_levels:

        try:

            if image.mode in ("RGBA", "LA"):
                working_image = image.convert("RGBA")
            else:
                working_image = image.convert("RGB")

            quantized = working_image.quantize(
                colors=colors,
                method=Image.Quantize.FASTOCTREE
            )

            buffer = BytesIO()

            quantized.save(
                buffer,
                format="PNG",
                optimize=True,
                compress_level=9
            )

            data = buffer.getvalue()

            if len(data) < len(best_data):
                best_data = data
                best_colors = colors

            if len(data) <= target_bytes:
                return data, f"PNG palette optimization ({colors} colors)"

        except Exception:
            continue

    if best_colors:
        method = f"PNG palette optimization ({best_colors} colors)"
    else:
        method = "PNG lossless optimization"

    return best_data, method


# ==========================================
# MAIN COMPRESSION FUNCTION
# ==========================================

def compress_image(image, output_format, target_kb):

    target_bytes = target_kb * 1024

    if output_format in ("JPEG", "WEBP"):

        data, quality = compress_lossy(
            image,
            output_format,
            target_bytes
        )

        method = f"Quality compression: {quality}%"

    elif output_format == "PNG":

        data, method = compress_png(
            image,
            target_bytes
        )

    else:
        raise ValueError("Unsupported image format.")

    return data, method


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="header">
    <h1>🖼️ NA Image Compressor</h1>
    <p>Compress images from MB to KB without unnecessary resizing.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("⚙️ Settings")

    st.write("NA Image Compressor")

    st.divider()

    st.info("""
    **Supported formats**

    - JPG
    - JPEG
    - PNG
    - WEBP
    """)

    st.write("**Features**")

    st.write("✓ Target-size compression")
    st.write("✓ Image preview")
    st.write("✓ Multiple output formats")
    st.write("✓ Download compressed image")

    st.divider()

    st.caption("Developed by NA Tech Labs")


# ==========================================
# IMAGE UPLOAD
# ==========================================

st.subheader("Upload Your Image")

uploaded_file = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png", "webp"],
    help="Maximum upload size is 20 MB."
)


if uploaded_file is not None:

    try:

        original_data = uploaded_file.getvalue()

        original_size = len(original_data)

        if original_size == 0:
            st.error("The uploaded file is empty.")
            st.stop()

        if original_size > 20 * 1024 * 1024:
            st.error("Maximum image upload size is 20 MB.")
            st.stop()

        image = Image.open(BytesIO(original_data))

        original_format = image.format or "PNG"

        if getattr(image, "n_frames", 1) > 1:
            st.error("Animated images are not supported. Upload a static image.")
            st.stop()

        image = ImageOps.exif_transpose(image)
        image.load()

        original_width, original_height = image.size

        st.success("Image uploaded successfully!")

        # ==================================
        # ORIGINAL IMAGE INFORMATION
        # ==================================

        st.subheader("Original Image")

        col1, col2 = st.columns(2)

        with col1:

            st.image(
                image,
                caption="Original Image",
                use_container_width=True
            )

        with col2:

            st.metric(
                "Original File Size",
                format_size(original_size)
            )

            st.metric(
                "Image Width",
                f"{original_width} px"
            )

            st.metric(
                "Image Height",
                f"{original_height} px"
            )

            st.metric(
                "Original Format",
                original_format
            )

        st.divider()

        # ==================================
        # COMPRESSION SETTINGS
        # ==================================

        st.subheader("Compression Settings")

        col3, col4 = st.columns(2)

        with col3:

            target_value = st.number_input(
                "Target File Size",
                min_value=1,
                max_value=20480,
                value=200,
                step=10,
                help="Enter the desired file size in KB."
            )

        with col4:

            size_unit = st.selectbox(
                "Target Size Unit",
                ["KB", "MB"]
            )

        if size_unit == "MB":
            target_kb = target_value * 1024
        else:
            target_kb = target_value

        st.caption(
            f"Target: {target_kb / 1024:.2f} MB "
            f"({target_kb:.0f} KB)"
        )

        format_mapping = {
            "Keep Original Format": {
                "JPG": "JPEG",
                "JPEG": "JPEG",
                "PNG": "PNG",
                "WEBP": "WEBP"
            }.get(original_format.upper(), "PNG"),

            "JPEG": "JPEG",
            "PNG": "PNG",
            "WEBP": "WEBP"
        }

        output_choice = st.selectbox(
            "Output Image Format",
            list(format_mapping.keys())
        )

        output_format = format_mapping[output_choice]

        st.caption(
            "JPEG does not preserve transparency. Transparent areas "
            "are replaced with white when converting to JPEG."
        )

        # ==================================
        # COMPRESSION BUTTON
        # ==================================

        if st.button(
            "🚀 Compress Image",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Compressing your image..."):

                compressed_data, method = compress_image(
                    image,
                    output_format,
                    target_kb
                )

            compressed_size = len(compressed_data)

            savings = (
                (original_size - compressed_size)
                / original_size
            ) * 100

            target_bytes = int(target_kb * 1024)

            achieved = compressed_size <= target_bytes

            st.session_state["compression_result"] = {
                "data": compressed_data,
                "format": output_format,
                "method": method,
                "original_size": original_size,
                "compressed_size": compressed_size,
                "savings": savings,
                "target": target_bytes,
                "width": original_width,
                "height": original_height
            }

        # ==================================
        # DISPLAY RESULTS
        # ==================================

        if "compression_result" in st.session_state:

            result = st.session_state["compression_result"]

            st.divider()

            st.subheader("📊 Compression Results")

            achieved = result["compressed_size"] <= result["target"]

            if achieved:

                st.success(
                    "Target file size successfully achieved!"
                )

            else:

                st.warning(
                    "The requested target could not be reached "
                    "with this format. The smallest available "
                    "result is displayed."
                )

            # File size comparison

            col5, col6 = st.columns(2)

            with col5:

                st.metric(
                    "Original Size",
                    format_size(result["original_size"])
                )

            with col6:

                st.metric(
                    "Compressed Size",
                    format_size(result["compressed_size"]),
                    delta=format_size(
                        result["compressed_size"] - result["original_size"]
                    ),
                    delta_color="inverse"
                )

            # Percentage reduction

            if result["savings"] > 0:

                st.metric(
                    "File Size Reduction",
                    f"{result['savings']:.2f}%"
                )

            else:

                st.metric(
                    "File Size Reduction",
                    "0%",
                    help="The converted image is not smaller than the original."
                )

            # Preview

            st.subheader("Compressed Image Preview")

            compressed_image = Image.open(
                BytesIO(result["data"])
            )

            preview_col1, preview_col2 = st.columns(2)

            with preview_col1:

                st.image(
                    image,
                    caption="Original",
                    use_container_width=True
                )

            with preview_col2:

                st.image(
                    compressed_image,
                    caption="Compressed",
                    use_container_width=True
                )

            st.info(
                f"Compression method: {result['method']}"
            )

            st.write(
                f"Dimensions preserved: "
                f"{result['width']} × {result['height']} pixels"
            )

            # Download

            extensions = {
                "JPEG": "jpg",
                "PNG": "png",
                "WEBP": "webp"
            }

            extension = extensions[result["format"]]

            st.download_button(
                label="⬇️ Download Compressed Image",
                data=result["data"],
                file_name=f"NA_compressed_image.{extension}",
                mime=get_mime_type(result["format"]),
                type="primary",
                use_container_width=True
            )

    except (UnidentifiedImageError, OSError):

        st.error(
            "Unable to read this image. Please upload a valid image."
        )

    except Exception as e:

        st.error(f"An error occurred: {e}")


else:

    st.info(
        "Upload an image to start compressing."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
    <h4>NA Image Compressor</h4>
    <p>Built with Python, Streamlit and Pillow.</p>
    <p>© 2026 NA Tech Labs. All rights reserved.</p>
</div>
""", unsafe_allow_html=True)
