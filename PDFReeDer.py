from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.graphics.texture import Texture
import fitz  # PyMuPDF


class PDFReader(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"

        self.doc = None
        self.page_index = 0

        # File chooser
        self.file_chooser = FileChooserListView(filters=["*.pdf"], size_hint=(1, 0.55))
        self.add_widget(self.file_chooser)

        # Controls row
        controls = BoxLayout(size_hint=(1, 0.1))

        self.open_btn = Button(text="Open Selected PDF")
        self.open_btn.bind(on_release=self.load_pdf)

        self.prev_btn = Button(text="Prev", disabled=True)
        self.prev_btn.bind(on_release=self.prev_page)

        self.next_btn = Button(text="Next", disabled=True)
        self.next_btn.bind(on_release=self.next_page)

        self.page_label = Label(text="Page: -/-", size_hint=(0.35, 1))

        controls.add_widget(self.open_btn)
        controls.add_widget(self.prev_btn)
        controls.add_widget(self.next_btn)
        controls.add_widget(self.page_label)
        self.add_widget(controls)

        # Display
        self.image = Image(allow_stretch=True, keep_ratio=True, size_hint=(1, 0.35))
        self.add_widget(self.image)

    def load_pdf(self, _instance):
        if not self.file_chooser.selection:
            return

        selected_pdf = self.file_chooser.selection[0]

        # Close existing doc if any
        if self.doc is not None:
            self.doc.close()

        self.doc = fitz.open(selected_pdf)
        self.page_index = 0
        self.render_page()

    def render_page(self):
        if self.doc is None:
            return

        page = self.doc.load_page(self.page_index)
        pix = page.get_pixmap()  # default render

        self.image.texture = self.pixmap_to_texture(pix)
        self.update_controls()

    def update_controls(self):
        total = len(self.doc) if self.doc else 0
        if total:
            self.page_label.text = f"Page: {self.page_index + 1}/{total}"
            self.prev_btn.disabled = self.page_index <= 0
            self.next_btn.disabled = self.page_index >= total - 1
        else:
            self.page_label.text = "Page: -/-"
            self.prev_btn.disabled = True
            self.next_btn.disabled = True

    def next_page(self, _instance):
        if self.doc and self.page_index < len(self.doc) - 1:
            self.page_index += 1
            self.render_page()

    def prev_page(self, _instance):
        if self.doc and self.page_index > 0:
            self.page_index -= 1
            self.render_page()

    def pixmap_to_texture(self, pixmap):
        # Handle RGB vs RGBA pixmaps safely
        if pixmap.alpha:
            fmt = "rgba"
        else:
            fmt = "rgb"

        texture = Texture.create(size=(pixmap.width, pixmap.height), colorfmt=fmt)
        texture.blit_buffer(pixmap.samples, colorfmt=fmt, bufferfmt="ubyte")
        texture.flip_vertical()  # makes it display correctly in Kivy
        return texture


class PDFApp(App):
    def build(self):
        return PDFReader()


if __name__ == "__main__":
    PDFApp().run()
