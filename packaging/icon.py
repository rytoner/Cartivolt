from PySide6.QtSvg import QSvgRenderer
from PySide6.QtGui import QImage,QPainter
from pathlib import Path
from PIL import Image
svg=QSvgRenderer('packaging/Cartivolt.svg')
assert svg.isValid()
im=QImage(1024,1024,QImage.Format_ARGB32_Premultiplied)
im.fill(0)
p=QPainter(im)
svg.render(p)
p.end()
im.save('packaging/Cartivolt.png')
icon=Image.open('packaging/Cartivolt.png')
icon.resize((512,512),Image.Resampling.LANCZOS).save('carthage/assets/icons/carthage-512.png')
icon.save('packaging/Cartivolt.ico',sizes=[(x,x) for x in (16,20,24,32,40,48,64,96,128,256)])
