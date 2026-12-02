"""
QR Code Generator with GUI

A desktop application that creates QR codes from:
  - Plain text
  - Website URLs
  - Wi-Fi network credentials (WPA/WEP/nopassword standard)
  - Contact details (vCard format: name, address, city, state, zip, phone, email)

Displays the generated QR code in the window and can save it as a PNG.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import qrcode
from PIL import Image, ImageTk


class QRCodeApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("QR Code Generator")
        self.root.geometry("660x760")
        self.root.minsize(580, 660)

        # The PhotoImage must be kept alive or tkinter garbage-collects it.
        self.qr_image: ImageTk.PhotoImage | None = None

        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=15)
        container.pack(fill=tk.BOTH, expand=True)

        # ---- Type selection (radio buttons)
        type_frame = ttk.LabelFrame(container, text="Content type", padding=10)
        type_frame.pack(fill=tk.X, pady=(0, 12))

        self.type_var = tk.StringVar(value="text")

        types = [
            ("Plain text", "text"),
            ("Website URL", "url"),
            ("Wi-Fi network", "wifi"),
            ("Contact", "contact"),
        ]

        for i, (label, value) in enumerate(types):
            rb = ttk.Radiobutton(
                type_frame,
                text=label,
                value=value,
                variable=self.type_var,
                command=self._on_type_change,
            )
            rb.grid(row=0, column=i, padx=8, sticky=tk.W)

        # ---- Main content entry (used by Plain text and Website URL)
        self.content_frame = ttk.LabelFrame(container, text="Content", padding=10)
        self.content_frame.pack(fill=tk.X, pady=(0, 12))

        self.content_entry = ttk.Entry(self.content_frame)
        self.content_entry.pack(fill=tk.X)
        self.content_entry.insert(0, "https://example.com")

        # ---- Contact specific fields (shown only when Contact is selected)
        self.contact_frame = ttk.LabelFrame(
            container, text="Contact details", padding=10
        )

        fields = [
            ("Name:", "contact_name"),
            ("Street address:", "contact_address"),
            ("City:", "contact_city"),
            ("State:", "contact_state"),
            ("ZIP / postal code:", "contact_zip"),
            ("Phone:", "contact_phone"),
            ("Email:", "contact_email"),
        ]

        for row, (label, attr) in enumerate(fields):
            ttk.Label(self.contact_frame, text=label).grid(
                row=row, column=0, sticky=tk.W, pady=3
            )
            entry = ttk.Entry(self.contact_frame)
            entry.grid(row=row, column=1, sticky=tk.EW, padx=(8, 0), pady=3)
            setattr(self, attr, entry)

        self.contact_frame.columnconfigure(1, weight=1)

        # ---- Wi-Fi specific fields (shown only when Wi-Fi is selected)
        self.wifi_frame = ttk.LabelFrame(container, text="Wi-Fi details", padding=10)

        ttk.Label(self.wifi_frame, text="Network name (SSID):").grid(
            row=0, column=0, sticky=tk.W, pady=3
        )
        self.wifi_ssid = ttk.Entry(self.wifi_frame)
        self.wifi_ssid.grid(row=0, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        ttk.Label(self.wifi_frame, text="Password:").grid(
            row=1, column=0, sticky=tk.W, pady=3
        )
        self.wifi_password = ttk.Entry(self.wifi_frame, show="•")
        self.wifi_password.grid(row=1, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        ttk.Label(self.wifi_frame, text="Security:").grid(
            row=2, column=0, sticky=tk.W, pady=3
        )
        self.wifi_security = ttk.Combobox(
            self.wifi_frame, values=["WPA", "WEP", "nopassword"], state="readonly"
        )
        self.wifi_security.current(0)
        self.wifi_security.grid(row=2, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

        self.wifi_frame.columnconfigure(1, weight=1)

        # ---- Generate / Save buttons
        button_frame = ttk.Frame(container)
        button_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Button(button_frame, text="Generate QR code", command=self.generate).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(button_frame, text="Save PNG...", command=self.save_png).pack(
            side=tk.LEFT
        )

        # ---- QR code display area
        display_frame = ttk.LabelFrame(container, text="QR code preview", padding=10)
        display_frame.pack(fill=tk.BOTH, expand=True)

        self.qr_label = ttk.Label(display_frame, anchor=tk.CENTER)
        self.qr_label.pack(fill=tk.BOTH, expand=True)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(container, textvariable=self.status_var, relief=tk.SUNKEN).pack(
            fill=tk.X, pady=(10, 0)
        )

        # Initialize field visibility
        self._on_type_change()

    # ------------------------------------------------------------------ logic
    def _on_type_change(self) -> None:
        """Show/hide the extra field panels based on the selected content type."""
        qtype = self.type_var.get()

        # Hide all optional panels first.
        self.contact_frame.pack_forget()
        self.wifi_frame.pack_forget()

        if qtype == "contact":
            self.contact_frame.pack(fill=tk.X, pady=(0, 12), after=self.content_frame)
        elif qtype == "wifi":
            self.wifi_frame.pack(fill=tk.X, pady=(0, 12), after=self.content_frame)

    def _build_payload(self) -> str:
        """Assemble the string to encode based on the selected type."""
        qtype = self.type_var.get()

        if qtype == "wifi":
            ssid = self.wifi_ssid.get().strip()
            password = self.wifi_password.get().strip()
            security = self.wifi_security.get().strip().upper() or "WPA"
            if not ssid:
                raise ValueError("Please enter a network name (SSID).")
            # Standard Wi-Fi QR format understood by iOS and Android.
            return f"WIFI:S:{ssid};T:{security};P:{password};;"

        if qtype == "url":
            url = self.content_entry.get().strip()
            if not url:
                raise ValueError("Please enter a website URL.")
            if not url.lower().startswith(("http://", "https://")):
                url = "https://" + url
            return url

        if qtype == "contact":
            name = self.contact_name.get().strip()
            address = self.contact_address.get().strip()
            city = self.contact_city.get().strip()
            state = self.contact_state.get().strip()
            zip_code = self.contact_zip.get().strip()
            phone = self.contact_phone.get().strip()
            email = self.contact_email.get().strip()

            if not name:
                raise ValueError("Please enter a name.")

            # Standard vCard 3.0 format understood by phone contact scanners.
            lines = [
                "BEGIN:VCARD",
                "VERSION:3.0",
                f"FN:{name}",
                f"ADR:;;{address};{city};{state};{zip_code}",
                f"TEL:{phone}",
                f"EMAIL:{email}",
                "END:VCARD",
            ]
            return "\n".join(lines)

        # Plain text
        text = self.content_entry.get().strip()
        if not text:
            raise ValueError("Please enter some text.")
        return text

    def generate(self) -> None:
        """Generate the QR code and show it in the window."""
        try:
            data = self._build_payload()
        except ValueError as exc:
            messagebox.showerror("Missing information", str(exc))
            return

        try:
            qr = qrcode.QRCode(
                version=None,          # auto-select size
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)

            img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

            # Resize for display (keep a max dimension so it fits the window).
            img.thumbnail((500, 500))
            self.qr_image = ImageTk.PhotoImage(img)
            self.qr_label.configure(image=self.qr_image, text="")
            self.qr_label.image = self.qr_image

            self.last_pil_image = img
            self.status_var.set(f"QR code generated ({len(data)} characters encoded)")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"Failed to generate QR code:\n{exc}")

    def save_png(self) -> None:
        """Save the displayed QR code as a PNG file."""
        if not hasattr(self, "last_pil_image") or self.qr_image is None:
            messagebox.showwarning("Nothing to save", "Generate a QR code first.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("All files", "*.*")],
            title="Save QR code as",
        )
        if not file_path:
            return

        try:
            self.last_pil_image.save(file_path, format="PNG")
            self.status_var.set(f"Saved to {file_path}")
            messagebox.showinfo("Saved", f"QR code saved to:\n{file_path}")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Save error", f"Could not save file:\n{exc}")


def main() -> None:
    root = tk.Tk()
    app = QRCodeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
