import json
import os
import tkinter as tk
from tkinter import messagebox

DATA_FILE = "notenest_data.json"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"notes": [], "tasks": []}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


class NoteNestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NoteNest")
        self.root.geometry("800x500")
        self.data = load_data()
        self.current_id = None

        # Left side: list of notes
        left = tk.Frame(root)
        left.pack(side="left", fill="y", padx=10, pady=10)
        self.listbox = tk.Listbox(left, width=25, exportselection=False)
        self.listbox.pack(fill="y", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.select_note)
        tk.Button(left, text="New Note", command=self.new_note).pack(fill="x", pady=(8, 0))
        tk.Button(left, text="Delete Note", command=self.delete_note).pack(fill="x", pady=(4, 0))

        # Right side: editor
        right = tk.Frame(root)
        right.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        tk.Label(right, text="Title").pack(anchor="w")
        self.title_var = tk.StringVar()
        tk.Entry(right, textvariable=self.title_var).pack(fill="x")
        tk.Label(right, text="Note").pack(anchor="w", pady=(10, 0))
        self.body = tk.Text(right, wrap="word")
        self.body.pack(fill="both", expand=True)
        tk.Button(right, text="Save Note", command=self.save_note).pack(anchor="e", pady=(8, 0))

        self.refresh_list()

    def next_id(self):
        ids = [n["id"] for n in self.data["notes"]]
        return max(ids) + 1 if ids else 1

    def refresh_list(self):
        self.listbox.delete(0, "end")
        for note in self.data["notes"]:
            self.listbox.insert("end", note["title"])

    def new_note(self):
        self.current_id = None
        self.title_var.set("")
        self.body.delete("1.0", "end")
        self.listbox.selection_clear(0, "end")

    def select_note(self, event=None):
        selection = self.listbox.curselection()
        if not selection:
            return
        note = self.data["notes"][selection[0]]
        self.current_id = note["id"]
        self.title_var.set(note["title"])
        self.body.delete("1.0", "end")
        self.body.insert("1.0", note["body"])

    def save_note(self):
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("Missing title", "Please give your note a title.")
            return
        body = self.body.get("1.0", "end-1c")
        if self.current_id is None:
            note = {"id": self.next_id(), "title": title, "body": body}
            self.data["notes"].append(note)
            self.current_id = note["id"]
        else:
            for note in self.data["notes"]:
                if note["id"] == self.current_id:
                    note["title"] = title
                    note["body"] = body
        save_data(self.data)
        self.refresh_list()

    def delete_note(self):
        if self.current_id is None:
            return
        if messagebox.askyesno("Delete", "Delete this note?"):
            self.data["notes"] = [n for n in self.data["notes"] if n["id"] != self.current_id]
            save_data(self.data)
            self.new_note()
            self.refresh_list()


if __name__ == "__main__":
    root = tk.Tk()
    app = NoteNestApp(root)
    root.mainloop()
