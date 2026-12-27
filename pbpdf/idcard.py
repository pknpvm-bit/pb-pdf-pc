"""ID card sheet: crop, turn, drag and resize both sides before making the PDF."""
import cv2
import numpy as np
import pymupdf as fitz
from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QDoubleSpinBox, QGraphicsItem, QGraphicsPixmapItem,
                               QGraphicsScene, QGraphicsView, QHBoxLayout, QLabel, QPushButton, QRubberBand,
                               QVBoxLayout)

from .more_tools import picture

MM = 72 / 25.4


def load(path):
    pix = picture(path)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
    return cv2.cvtColor(a, cv2.COLOR_RGB2BGR)


def to_pixmap(img):
    rgb = np.ascontiguousarray(img[:, :, ::-1])
    h, w = rgb.shape[:2]
    return QPixmap.fromImage(QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888).copy())


class CropLabel(QLabel):
    def __init__(self, pixmap):
        super().__init__()
        self.setPixmap(pixmap)
        self.setFixedSize(pixmap.size())
        self.setCursor(Qt.CrossCursor)
        self.band = QRubberBand(QRubberBand.Rectangle, self)
        self.start = None

    def mousePressEvent(self, e):
        self.start = e.position().toPoint()
        self.band.setGeometry(QRect(self.start, QSize()))
        self.band.show()

    def mouseMoveEvent(self, e):
        if self.start is not None:
            self.band.setGeometry(QRect(self.start, e.position().toPoint()).normalized() & self.rect())


class CropDialog(QDialog):
    def __init__(self, img, parent=None):
        super().__init__(parent)
        self.setWindowTitle("মাউস টেনে রাখার অংশ বাছুন")
        self.img = img
        pix = to_pixmap(img)
        self.scale = min(800 / pix.width(), 520 / pix.height(), 1.0)
        self.view = CropLabel(pix.scaled(int(pix.width() * self.scale), int(pix.height() * self.scale),
                                         Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        lay = QVBoxLayout(self)
        lay.addWidget(self.view)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def result_image(self):
        r = self.view.band.geometry()
        if self.view.start is None or r.width() < 10 or r.height() < 10:
            return self.img
        s = self.scale
        return self.img[int(r.top() / s):int((r.bottom() + 1) / s), int(r.left() / s):int((r.right() + 1) / s)].copy()


class CardItem(QGraphicsPixmapItem):
    def __init__(self, img, x, y):
        super().__init__()
        self.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIsSelectable)
        self.setTransformationMode(Qt.SmoothTransformation)
        self.width_mm = 85.6
        self.setPos(x, y)
        self.set_image(img)

    def set_image(self, img):
        self.img = img
        self.setPixmap(to_pixmap(img))
        self.resize(self.width_mm)

    def resize(self, width_mm):
        self.width_mm = width_mm
        self.setScale(width_mm * MM / self.img.shape[1])

    def rect_pt(self):
        w = self.width_mm * MM
        return fitz.Rect(self.x(), self.y(), self.x() + w, self.y() + w * self.img.shape[0] / self.img.shape[1])


class IdCardDialog(QDialog):
    def __init__(self, front, back, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ID কার্ড সাজান")
        self.resize(760, 760)
        self.scene = QGraphicsScene(0, 0, 595, 842, self)
        self.scene.addRect(0, 0, 595, 842, QPen(Qt.gray), QColor("white"))
        w = 85.6 * MM
        x = (595 - 2 * w - 20) / 2
        self.cards = [CardItem(load(front), x, 60), CardItem(load(back), x + w + 20, 60)]
        for c in self.cards:
            self.scene.addItem(c)
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.SmoothPixmapTransform)
        self.view.setBackgroundBrush(QColor("#9ca3af"))
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("ছবিতে ক্লিক করে বাছুন, টেনে সরান।"))
        row = QHBoxLayout()
        self.size_box = QDoubleSpinBox()
        self.size_box.setRange(20, 200)
        self.size_box.setValue(85.6)
        self.size_box.setSuffix(" mm চওড়া")
        self.size_box.valueChanged.connect(lambda v: self.current().resize(v))
        row.addWidget(self.size_box)
        for text, slot in (("ক্রপ…", self.crop), ("ঘোরান", self.turn), ("পাশাপাশি", lambda: self.arrange(False)),
                           ("ওপর-নিচে", lambda: self.arrange(True))):
            b = QPushButton(text)
            b.setAutoDefault(False)
            b.clicked.connect(slot)
            row.addWidget(b)
        lay.addLayout(row)
        lay.addWidget(self.view)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.scene.selectionChanged.connect(self.picked)
        self.cards[0].setSelected(True)

    def fit(self):
        self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

    def showEvent(self, e):
        super().showEvent(e)
        self.fit()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def current(self):
        chosen = self.scene.selectedItems()
        return chosen[0] if chosen else self.cards[0]

    def picked(self):
        self.size_box.blockSignals(True)
        self.size_box.setValue(self.current().width_mm)
        self.size_box.blockSignals(False)

    def crop(self):
        card = self.current()
        d = CropDialog(card.img, self)
        if d.exec():
            card.set_image(d.result_image())

    def turn(self):
        card = self.current()
        card.set_image(cv2.rotate(card.img, cv2.ROTATE_90_CLOCKWISE))

    def arrange(self, stacked):
        a, b = (c.rect_pt() for c in self.cards)
        if stacked:
            self.cards[0].setPos((595 - a.width) / 2, 60)
            self.cards[1].setPos((595 - b.width) / 2, 80 + a.height)
        else:
            x = (595 - a.width - b.width - 20) / 2
            self.cards[0].setPos(x, 60)
            self.cards[1].setPos(x + a.width + 20, 60)

    def build(self):
        out = fitz.open()
        page = out.new_page(width=595, height=842)
        for c in self.cards:
            r = c.rect_pt()
            page.insert_image(r, stream=cv2.imencode(".png", c.img)[1].tobytes())
            page.draw_rect(r, width=0.3)
        return out.tobytes(garbage=3, deflate=True)
