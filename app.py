import io
from typing import Optional, Tuple

import streamlit as st
from PIL import Image

try:
	import stego  
except Exception as e:
	stego = None

class StegoAPI:
	def __init__(self):
		if stego is None:
			raise RuntimeError("stego.py not found or failed to import.")
		
		self.embed_func = stego.embed
		self.extract_func = stego.extract
		
	@staticmethod
	def _bytes_to_image(b: bytes) -> Image.Image:
		img = Image.open(io.BytesIO(b))
		return img.convert("RGBA")

	@staticmethod
	def _is_image_bytes(b: bytes) -> bool:
		try:
			img = Image.open(io.BytesIO(b))
			return True
		except Exception:
			return False

	@staticmethod
	def _image_to_png_bytes(img: Image.Image) -> bytes:
		buffer = io.BytesIO()
		img.save(buffer, format="PNG")
		return buffer.getvalue()

	def encode_image(self, cover_bytes: bytes, payload_bytes: bytes, password: Optional[str]) -> Tuple[bytes, str]:
		import os
		import tempfile

		with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as cover_f:
			cover_f.write(cover_bytes)
			cover_path = cover_f.name
		
		with tempfile.NamedTemporaryFile(suffix='.bin', delete=False) as payload_f:
			payload_f.write(payload_bytes)
			payload_path = payload_f.name
		
		with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as out_f:
			out_path = out_f.name
		
		try:
			self.embed_func(cover_path, payload_path, out_path=out_path, bits_per_channel=1, password=password)
			
			with open(out_path, 'rb') as f:
				result_bytes = f.read()
			
			return result_bytes, "image/png"
		finally:
			try:
				os.unlink(cover_path)
				os.unlink(payload_path)
				os.unlink(out_path)
			except:
				pass

	def decode_payload(self, stego_bytes: bytes, password: Optional[str]) -> Tuple[Optional[str], Optional[bytes]]:
		import os
		import tempfile

		with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as stego_f:
			stego_f.write(stego_bytes)
			stego_path = stego_f.name
		
		with tempfile.NamedTemporaryFile(suffix='.bin', delete=False) as out_f:
			out_path = out_f.name
		
		try:
			self.extract_func(stego_path, out_path=out_path, bits_per_channel=None, password=password)
			
			with open(out_path, 'rb') as f:
				data = f.read()
			
			try:
				text = data.decode('utf-8')
				return text, None
			except:
				return None, data
		finally:
			try:
				os.unlink(stego_path)
				os.unlink(out_path)
			except:
				pass

def _safe_image_preview(data: bytes) -> Optional[Image.Image]:
	try:
		return Image.open(io.BytesIO(data))
	except Exception:
		return None

st.set_page_config(page_title="Digital watermark Project", page_icon="🕵️", layout="centered")
st.title("Digital watermark Project")

try:
	api = StegoAPI()
except Exception as e:
	st.error(f"Error loading stego.py: {e}")
	st.stop()

tab_encode, tab_decode = st.tabs(["Encode", "Decode"])

with tab_encode:
	st.subheader("Encode (hide data in image)")
	
	cover = st.file_uploader("Cover image", type=["png", "jpg", "jpeg", "bmp"])
	
	mode = st.radio("Payload type", ["Text", "File"], horizontal=True)
	
	password = st.text_input("Password (optional)", type="password")
	enc_out_name = st.text_input("Output filename", value="stego.png", key="encode_outname", help="Filename for the generated stego image or file.")
	
	payload_bytes = None
	if mode == "Text":
		txt = st.text_area("Secret message")
		if txt:
			payload_bytes = txt.encode("utf-8")
	else:
		secret_file = st.file_uploader("Secret file to hide", type=None)
		if secret_file is not None:
			payload_bytes = secret_file.read()

	if st.button("Encode", disabled=cover is None or not payload_bytes):
		if cover is None or not payload_bytes:
			st.warning("Provide a cover image and a payload.")
		else:
			with st.spinner("Encoding..."):
				try:
					cover_bytes = cover.read()
					out_bytes, mime = api.encode_image(cover_bytes, payload_bytes, password or None)
					img = _safe_image_preview(out_bytes) if mime == "image/png" else None
					if img:
						st.image(img, caption="Output Image Preview", use_container_width=True)
						st.download_button("Download image", data=out_bytes, file_name=(enc_out_name or "stego.png"), mime="image/png")
					else:
						st.success("Payload embedded. Download the produced file.")
						st.download_button("Download output", data=out_bytes, file_name=(enc_out_name or "output.bin"), mime=mime)
				except Exception as e:
					st.error(f"Encode failed: {e}")

with tab_decode:
	st.subheader("Decode (extract data from image)")
	stego_file = st.file_uploader("Input image", type=["png", "jpg", "jpeg", "bmp"], key="decode_upl")
	password_d = st.text_input("Password (optional)", type="password", key="decode_pwd")
	dec_text_name = st.text_input("Text filename", value="extracted.txt", key="decode_textname")
	dec_blob_name = st.text_input("Binary filename", value="extracted.bin", key="decode_outbin")
	if st.button("Decode", disabled=stego_file is None):
		if stego_file is None:
			st.warning("Provide a stego image.")
		else:
			with st.spinner("Decoding..."):
				try:
					stego_bytes = stego_file.read()
					text, blob = api.decode_payload(stego_bytes, password_d or None)
					if text is not None:
						st.success("Extracted text:")
						st.code(text)
						st.download_button("Download extracted text", data=text.encode("utf-8"), file_name=(dec_text_name or "extracted.txt"), mime="text/plain")
					elif blob is not None:
						img = _safe_image_preview(blob)
						if img:
							st.image(img, caption="Extracted Image", use_container_width=True)
						st.download_button("Download extracted data", data=blob, file_name=(dec_blob_name or "extracted.bin"))
					else:
						st.info("Nothing extracted.")
				except Exception as e:
					st.error(f"Decode failed: {e}")
