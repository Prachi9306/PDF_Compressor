import streamlit as st
import os
import subprocess
import tempfile
from compressor import compress_pdf, compress_with_ghostscript, get_gs_command

st.set_page_config(page_title="PDF Compressor", layout="centered")
st.title("📄 PDF Compressor")
st.markdown("Upload your PDF and compress it easily. For PDFs with images and text, Ghostscript often gives better reduction—try it first!")

# Check if Ghostscript is available
try:
    subprocess.run([get_gs_command(), "--version"], capture_output=True, check=True)
    default_method = "Ghostscript"
except:
    default_method = "PyMuPDF"
    st.warning("Ghostscript not detected—install it for better compression on mixed PDFs. Falling back to PyMuPDF.")

# File uploader
uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file is not None:
    method = st.selectbox("Compression Method", ["Ghostscript", "PyMuPDF"], index=0 if default_method == "Ghostscript" else 1)

    if method == "PyMuPDF":
        quality = st.slider("Compression Quality (lower = smaller file)", 10, 100, 50)  # Lower default for better chance of reduction
        st.caption("For images: Try 30-50 if size expands.")
    else:
        level_options = ["screen (low quality, small size)", "ebook (medium)", "printer (high quality)"]
        level = st.selectbox("Compression Level", level_options, index=1)
        level_map = {"screen (low quality, small size)": "screen", "ebook (medium)": "ebook", "printer (high quality)": "printer"}
        st.caption("Recommended: 'screen' for max reduction, 'ebook' for balance.")

    if st.button("🚀 Compress PDF", type="primary"):
        # Create temporary input file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_in:
            tmp_in.write(uploaded_file.getbuffer())
            input_path = tmp_in.name

        output_path = tempfile.mktemp(suffix="_compressed.pdf")

        try:
            with st.spinner("Compressing... Please wait"):
                if method == "PyMuPDF":
                    compress_pdf(input_path, output_path, quality=quality)
                else:
                    compress_with_ghostscript(input_path, output_path, level=level_map[level])

            orig_size = os.path.getsize(input_path) / 1024
            comp_size = os.path.getsize(output_path) / 1024
            reduction = ((orig_size - comp_size) / orig_size) * 100 if orig_size > 0 else 0

            if comp_size < orig_size:
                st.success(f"✅ Compression complete! Reduced by {reduction:.1f}%")
            else:
                st.warning(f"⚠️ File size did not decrease ({reduction:.1f}%). Try Ghostscript 'screen' level or lower PyMuPDF quality.")

            st.info(f"Original: **{orig_size:.1f} KB** → Compressed: **{comp_size:.1f} KB**")

            # Download button
            with open(output_path, "rb") as f:
                st.download_button(
                    label="📥 Download Compressed PDF",
                    data=f,
                    file_name="compressed.pdf",
                    mime="application/pdf"
                )

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
        finally:
            # Cleanup temporary files
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except:
                        pass