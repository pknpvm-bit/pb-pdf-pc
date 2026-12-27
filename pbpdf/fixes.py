"""Stamp / signature from a file, bulk split, image page, Ghostscript lookup."""
import datetime
import glob
import os
import shutil

import cv2
import numpy as np
import pymupdf as fitz
from PySide6.QtCore import QUrl
from PySide6.QtGui import QAction, QDesktopServices
from PySide6.QtWidgets import QFileDialog, QMessageBox

from . import textutil
from .icons import badge_icon
from .settings import settings, sub_dir
from .strings import STR

IMAGES = "Images (*.png *.jpg *.jpeg *.bmp *.webp)"


def clear_paper(path, out_path):
    """Make white paper transparent but keep the stamp's own colour."""
    img = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError("ছবিটি খোলা গেল না")
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 3:
        darkest = img.min(axis=2).astype(np.float32)
        alpha = np.clip((235 - darkest) * 255 / 75, 0, 255).astype(np.uint8)
        img = np.dstack([img, alpha])
    cv2.imencode(".png", img)[1].tofile(str(out_path))


def find_ghostscript(parent):
    """PATH, the usual install folders, or a file the person points at once."""
    saved = settings().get("ghostscript", "")
    if saved and os.path.isfile(saved):
        return saved
    found = shutil.which("gswin64c") or shutil.which("gswin32c") or shutil.which("gs")
    if not found:
        hits = []
        for root in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
            if root:
                hits += glob.glob(os.path.join(root, "gs", "*", "bin", "gswin*c.exe"))
        found = sorted(hits)[-1] if hits else None
    if found:
        return found
    box = QMessageBox(parent)
    box.setWindowTitle("PB PDF")
    box.setText("PDF/A বানাতে বিনামূল্যের Ghostscript লাগে, এই PC-তে পাওয়া যায়নি।\n"
                "Download করে install করুন, তারপর আবার চেষ্টা করুন (PATH-এ যোগ করতে হবে না)।")
    download = box.addButton("Download পাতা খুলুন", QMessageBox.AcceptRole)
    browse = box.addButton("ফাইল দেখিয়ে দিন…", QMessageBox.ActionRole)
    box.addButton(QMessageBox.Cancel)
    box.exec()
    if box.clickedButton() is download:
        QDesktopServices.openUrl(QUrl("https://ghostscript.com/releases/gsdnld.html"))
    elif box.clickedButton() is browse:
        path, _ = QFileDialog.getOpenFileName(parent, "gswin64c.exe", "", "Ghostscript (gswin*c.exe)")
        if path:
            settings().set("ghostscript", path)
            return path
    return None


def add_page_tools(window, ribbon, layout):
    def action(key, en, bn, badge, slot):
        STR[key] = STR[key + ".s"] = (en, bn)
        a = QAction(window)
        a.pb_key = key
        window.T(a.setText, key)
        a.setIcon(badge_icon(badge, "#7c3aed"))
        a.triggered.connect(slot)
        return a

    STR["grp.addpage"] = ("Add page", "পাতা যোগ")
    STR["grp.a4"] = ("Arrange & split", "সাজান ও ভাগ")
    ribbon.group(layout, "grp.addpage", [action("fx.imgpage", "Picture", "ছবি", "+IMG",
                                                lambda _=False: window.add_image_page())])
    impose = window.cmd["pg.impose"]
    STR["pg.impose.s"] = ("A4 layout", "A4 সাজান")
    impose.setIcon(badge_icon("A4", "#7c3aed"))
    bulk = action("fx.bulk", "Bulk split", "Bulk split", "SP", lambda _=False: window.split_dialog(every=6))
    ribbon.group(layout, "grp.a4", [impose, bulk])


class FixesMixin:
    def _stamp_text_chosen(self, text):
        self.tool_opts.stamp_text = text or "APPROVED"
        self.tool_opts.stamp_image = None

    def _take_file(self, folder, maker):
        path, _ = QFileDialog.getOpenFileName(self, "ছবি", "", IMAGES)
        if not path:
            return None
        out = sub_dir(folder) / ("f_%s.png" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        try:
            maker(path, out)
        except Exception as e:
            QMessageBox.warning(self, "PB PDF", str(e))
            return None
        self.status(os.path.basename(path))
        return str(out)

    def choose_stamp_file(self):
        path = self._take_file("stamps", clear_paper)
        if path:
            self.tool_opts.stamp_image = path

    def choose_signature_file(self):
        path = self._take_file("signatures", textutil.knock_out_white)
        if path:
            self.tool_opts.signature_path = path

    def add_image_page(self):
        t = self._tab()
        if not t:
            return
        paths, _ = QFileDialog.getOpenFileNames(self, "ছবি", "", IMAGES)
        if not paths:
            return
        after = t.view.current_page() + 1

        def fn(d):
            for k, p in enumerate(paths):
                at = after + k
                page = d.new_page(pno=at if at < len(d) else -1, width=595, height=842)
                page.insert_image(fitz.Rect(30, 30, 565, 812), filename=p)

        self.mutate(t, fn)
