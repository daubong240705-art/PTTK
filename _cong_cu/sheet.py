"""python -X utf8 sheet.py <pdf> <png_out>: ảnh xem nhanh các trang + vị trí cuối nội dung mỗi trang."""
import sys
import fitz
from PIL import Image
d = fitz.open(sys.argv[1])
ims = []
for p in d:
    pix = p.get_pixmap(dpi=40)
    ims.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    ys = [b[3] for b in p.get_text("blocks")] + [x["bbox"][3] for x in p.get_image_info()]
    print(p.number + 1, "nội dung tới y =", round(max(ys)), "/ 842")
w, h = ims[0].size
cols = 4
rows = (len(ims) + cols - 1) // cols
s = Image.new("RGB", (cols * w, rows * h), "gray")
for i, im in enumerate(ims):
    s.paste(im, ((i % cols) * w, (i // cols) * h))
s.save(sys.argv[2])
