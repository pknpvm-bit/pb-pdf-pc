"""Bijoy (SutonnyMJ) text to Unicode. The source document is never changed."""
from bijoy2unicode.converter import Unicode
from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout
from .strings import STR

STR["x.bijoy"] = ("Bijoy to Unicode", "Bijoy থেকে Unicode")

_CONVERTER = Unicode()


def convert(text):
    """Return (unicode text, characters that had no mapping)."""
    out = _CONVERTER.convertBijoyToUnicode(text)
    unknown = sorted({c for c in out if ord(c) > 126 and not "\u0980" <= c <= "\u09ff"
                      and c not in "।॥‘’“”\u200c\u200d"})
    return out, unknown


class BijoyMixin:
    def bijoy_window(self):
        d = QDialog(self)
        d.resize(600, 520)
        lay = QVBoxLayout(d)
        src, out, note = QPlainTextEdit(), QPlainTextEdit(), QLabel()
        note.setWordWrap(True)
        tab = self._tab()
        if tab:
            src.setPlainText("\n".join(p.get_text() for p in tab.doc))
        button = QPushButton("রূপান্তর করুন")

        def run():
            text, unknown = convert(src.toPlainText())
            out.setPlainText(text)
            note.setText("চেনা যায়নি: " + " ".join(unknown[:30]) if unknown else "মূল লেখার সাথে মিলিয়ে নিন।")

        button.clicked.connect(run)
        copy, save = QPushButton("কপি করুন"), QPushButton("Word-এ সেভ")
        copy.clicked.connect(lambda: QApplication.clipboard().setText(out.toPlainText()))

        def save_word():
            path, _ = QFileDialog.getSaveFileName(d, "Save", "unicode.docx", "Word (*.docx)")
            if path:
                import docx
                word = docx.Document()
                for line in out.toPlainText().split("\n"):
                    word.add_paragraph(line)
                try:
                    word.save(path)
                except OSError as e:
                    note.setText(str(e))

        save.clicked.connect(save_word)
        for x in (QLabel("Bijoy লেখা (ইংরেজি অংশ বাদ দিন)"), src, button, out, copy, save, note):
            lay.addWidget(x)
        d.show()
