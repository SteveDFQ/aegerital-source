from PIL import Image
def I(n, w):
    i = Image.open(n).convert("RGB"); return i.resize((w, int(i.height * w / i.width)))
s = "../site/img/ae_"
W = Image.new("RGB", (1640, 1640), "white")
W.paste(I(s + "compare.jpg", 1100), (0, 0)); W.paste(I(s + "3d.jpg", 1100), (0, 595))
W.paste(I(s + "zone.jpg", 530), (1108, 0)); W.paste(I(s + "forest.jpg", 530), (1108, 385))
W.paste(I(s + "sheet.jpg", 530), (0, 1150)); W.paste(I(s + "close.jpg", 530), (545, 1150))
W.paste(I("work/phone.png", 390), (1108, 775)); W.save("work/h.jpg", quality=88)
