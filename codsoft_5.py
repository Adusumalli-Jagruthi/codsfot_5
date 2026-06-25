
import customtkinter as ctk
from tkinter import messagebox
import json, os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ContactBook:
    FILE_NAME = "contacts.json"

    def __init__(self, root):
        self.root = root
        self.root.title("Professional Contact Book")
        self.root.geometry("1000x650")

        self.contacts = []
        self.selected_index = None

        self.load_contacts()
        self.create_ui()
        self.refresh_contacts()

    def create_ui(self):
        header = ctk.CTkFrame(self.root)
        header.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(header, text="📇 Contact Book Manager",
                     font=("Segoe UI", 24, "bold")).pack(side="left", padx=15)

        self.count_label = ctk.CTkLabel(header, text="Contacts: 0")
        self.count_label.pack(side="right", padx=10)

        self.theme_switch = ctk.CTkSwitch(
            header, text="Dark Mode", command=self.toggle_theme)
        self.theme_switch.select()
        self.theme_switch.pack(side="right", padx=10)

        main = ctk.CTkFrame(self.root)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        left = ctk.CTkFrame(main, width=320)
        left.pack(side="left", fill="y", padx=10, pady=10)

        self.name_entry = ctk.CTkEntry(left, placeholder_text="Name")
        self.name_entry.pack(fill="x", padx=10, pady=5)

        self.phone_entry = ctk.CTkEntry(left, placeholder_text="Phone")
        self.phone_entry.pack(fill="x", padx=10, pady=5)

        self.email_entry = ctk.CTkEntry(left, placeholder_text="Email")
        self.email_entry.pack(fill="x", padx=10, pady=5)

        self.address_entry = ctk.CTkTextbox(left, height=100)
        self.address_entry.pack(fill="x", padx=10, pady=5)

        for text, cmd in [
            ("Add Contact", self.add_contact),
            ("Update Contact", self.update_contact),
            ("Delete Contact", self.delete_contact),
            ("Backup", self.export_backup),
            ("Clear", self.clear_fields)
        ]:
            ctk.CTkButton(left, text=text, command=cmd).pack(fill="x", padx=10, pady=4)

        right = ctk.CTkFrame(main)
        right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.search_entry = ctk.CTkEntry(right, placeholder_text="🔍 Search")
        self.search_entry.pack(fill="x", padx=10, pady=10)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_contacts())

        self.contact_frame = ctk.CTkScrollableFrame(right)
        self.contact_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.status = ctk.CTkLabel(self.root, text="Ready", anchor="w")
        self.status.pack(fill="x", padx=10, pady=5)

    def toggle_theme(self):
        ctk.set_appearance_mode("dark" if self.theme_switch.get() else "light")

    def load_contacts(self):
        if os.path.exists(self.FILE_NAME):
            try:
                with open(self.FILE_NAME, "r", encoding="utf-8") as f:
                    self.contacts = json.load(f)
            except:
                self.contacts = []

    def save_contacts(self):
        with open(self.FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(self.contacts, f, indent=4)

    def add_contact(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get("1.0", "end").strip()

        if not name or not phone:
            messagebox.showwarning("Warning", "Name and phone required")
            return

        if not phone.isdigit():
            messagebox.showwarning("Warning", "Phone must contain digits only")
            return

        for c in self.contacts:
            if c["name"].lower() == name.lower() and c["phone"] == phone:
                messagebox.showwarning("Duplicate", "Contact already exists")
                return

        self.contacts.append({
            "name": name, "phone": phone,
            "email": email, "address": address
        })

        self.contacts.sort(key=lambda x: x["name"].lower())
        self.save_contacts()
        self.refresh_contacts()
        self.clear_fields()
        self.status.configure(text="Contact Added")

    def update_contact(self):
        if self.selected_index is None:
            return

        self.contacts[self.selected_index] = {
            "name": self.name_entry.get().strip(),
            "phone": self.phone_entry.get().strip(),
            "email": self.email_entry.get().strip(),
            "address": self.address_entry.get("1.0", "end").strip()
        }

        self.contacts.sort(key=lambda x: x["name"].lower())
        self.save_contacts()
        self.refresh_contacts()
        self.status.configure(text="Contact Updated")

    def delete_contact(self):
        if self.selected_index is None:
            return

        if messagebox.askyesno("Delete", "Delete selected contact?"):
            del self.contacts[self.selected_index]
            self.save_contacts()
            self.refresh_contacts()
            self.clear_fields()
            self.status.configure(text="Contact Deleted")

    def clear_fields(self):
        self.selected_index = None
        self.name_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.address_entry.delete("1.0", "end")

    def select_contact(self, idx):
        self.clear_fields()
        self.selected_index = idx
        c = self.contacts[idx]

        self.name_entry.insert(0, c["name"])
        self.phone_entry.insert(0, c["phone"])
        self.email_entry.insert(0, c["email"])
        self.address_entry.insert("1.0", c["address"])

    def export_backup(self):
        with open("contacts_backup.json", "w", encoding="utf-8") as f:
            json.dump(self.contacts, f, indent=4)
        messagebox.showinfo("Success", "Backup created")

    def refresh_contacts(self):
        for w in self.contact_frame.winfo_children():
            w.destroy()

        search = self.search_entry.get().lower().strip()
        shown = 0

        for i, c in enumerate(self.contacts):
            text = f'{c["name"]} {c["phone"]} {c["email"]} {c["address"]}'.lower()
            if search and search not in text:
                continue

            shown += 1

            card = ctk.CTkButton(
                self.contact_frame,
                text=f'👤 {c["name"]}\n📞 {c["phone"]}\n📧 {c["email"]}',
                anchor="w",
                height=70,
                command=lambda idx=i: self.select_contact(idx)
            )
            card.pack(fill="x", padx=5, pady=5)

        self.count_label.configure(text=f"Showing {shown}/{len(self.contacts)}")

if __name__ == "__main__":
    root = ctk.CTk()
    app = ContactBook(root)
    root.mainloop()
