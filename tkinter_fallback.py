import tkinter as tk  # Imported for native GUI; applied for no-browser fallback.
from tkinter import ttk, messagebox  # Imported for widgets; applied for tabs and dialogs.
from core import *  # Imports backend; applied for shared logic.
from PIL import ImageTk, Image  # Imported for image handling; applied for waveform display.

root = tk.Tk()  # Creates window; applied as UI root.
root.title("System-Man-Voicing (Tkinter Fallback)")  # Sets title.
root.geometry("800x600")  # Sets size; applied for layout.

notebook = ttk.Notebook(root)  # Tab container; applied for organization.
notebook.pack(fill="both", expand=True)  # Packs; applied to resize with window.

# New Project Tab.
new_tab = ttk.Frame(notebook)  # Frame.
notebook.add(new_tab, text="New Project")  # Adds tab.

ttk.Label(new_tab, text="Project Name:").grid(row=0, column=0)  # Label.
name_entry = ttk.Entry(new_tab)  # Entry.
name_entry.grid(row=0, column=1)  # Places.

ttk.Label(new_tab, text="Notes:").grid(row=1, column=0)  # Label.
notes_entry = ttk.Entry(new_tab)  # Entry.
notes_entry.grid(row=1, column=1)  # Places.

ttk.Label(new_tab, text="Duration (s):").grid(row=2, column=0)  # Label.
duration_scale = tk.Scale(new_tab, from_=1, to=900, orient="horizontal")  # Slider.
duration_scale.set(60)  # Default.
duration_scale.grid(row=2, column=1)  # Places.

ttk.Label(new_tab, text="Text:").grid(row=3, column=0)  # Label.
text_entry = ttk.Entry(new_tab)  # Entry.
text_entry.grid(row=3, column=1)  # Places.

ttk.Label(new_tab, text="Emotion:").grid(row=4, column=0)  # Label.
emotion_combo = ttk.Combobox(new_tab, values=["neutral", "happy", "sad"])  # Dropdown.
emotion_combo.set("neutral")  # Default.
emotion_combo.grid(row=4, column=1)  # Places.

status_label = ttk.Label(new_tab, text="Status:")  # Status label.
status_label.grid(row=5, column=0, columnspan=2)  # Spans.

waveform_label = ttk.Label(new_tab)  # Image label.
waveform_label.grid(row=6, column=0, columnspan=2)  # Places.

def run_new_tk():  # Handler for start.
    try:  # Error handling.
        status_label.config(text="Creating...")  # Updates status.
        pid = create_project(name_entry.get(), notes_entry.get())  # Creates project.
        status_label.config(text="Recording...")  # Progress.
        raw = record_audio(duration_scale.get(), pid)  # Records.
        update_project(pid, recording_path=raw)  # Updates.
        show_waveform(raw)  # Shows preview.
        status_label.config(text="Enhancing...")  # Progress.
        enhanced = enhance_audio(raw, pid)  # Enhances.
        update_project(pid, enhanced_path=enhanced)  # Updates.
        show_waveform(enhanced)  # Preview.
        status_label.config(text="Synthesizing...")  # Progress.
        mp3, bench = clone_synthesize(enhanced, text_entry.get(), pid, emotion_combo.get())  # Synthesizes.
        update_project(pid, output_mp3=mp3)  # Updates.
        status_label.config(text=f"Done!{bench}")  # Final status.
        messagebox.showinfo("Success", f"MP3: {mp3}")  # Success popup.
    except ValueError as e:
        status_label.config(text=str(e))  # Error display.

ttk.Button(new_tab, text="Start", command=run_new_tk).grid(row=7, column=0, columnspan=2)  # Button.

def show_waveform(file):  # Displays waveform.
    img_path = generate_waveform(file)  # Generates image.
    img = ImageTk.PhotoImage(Image.open(img_path).resize((400, 200)))  # Loads and resizes.
    waveform_label.config(image=img)  # Updates label.
    waveform_label.image = img  # Keeps reference.

# History Tab.
hist_tab = ttk.Frame(notebook)  # Frame.
notebook.add(hist_tab, text="History")  # Adds tab.

search_entry = ttk.Entry(hist_tab)  # Search entry.
search_entry.pack()  # Packs.
ttk.Button(hist_tab, text="Search/Refresh", command=lambda: update_tree(search_entry.get())).pack()  # Button.

tree = ttk.Treeview(hist_tab, columns=("ID", "Name", "Timestamp", "Notes"), show="headings")  # Table.
tree.pack(fill="both", expand=True)  # Fills space.

def update_tree(query):  # Updates table.
    for item in tree.get_children(): tree.delete(item)  # Clears.
    history = search_history(query) if query else get_history()  # Fetches.
    for row in history:  # Inserts rows.
        tree.insert("", "end", values=(row[0], row[1], row[2], row[6]))

# Edit inputs.
ttk.Label(hist_tab, text="ID to Edit:").pack()  # Label.
id_entry = ttk.Entry(hist_tab)  # Entry.
id_entry.pack()  # Packs.

ttk.Label(hist_tab, text="New Text:").pack()  # Label.
new_text_entry = ttk.Entry(hist_tab)  # Entry.
new_text_entry.pack()  # Packs.

ttk.Label(hist_tab, text="New Notes:").pack()  # Label.
new_notes_entry = ttk.Entry(hist_tab)  # Entry.
new_notes_entry.pack()  # Packs.

ttk.Label(hist_tab, text="New Emotion:").pack()  # Label.
new_emotion_combo = ttk.Combobox(hist_tab, values=["neutral", "happy", "sad"])  # Dropdown.
new_emotion_combo.set("neutral")  # Default.
new_emotion_combo.pack()  # Packs.

def edit_tk():  # Edit handler.
    try:  # Error handling.
        pid = int(id_entry.get())  # Gets ID.
        proj = load_project(pid)  # Loads.
        if not proj:
            messagebox.showerror("Error", "Not found")  # Error popup.
            return
        enhanced = proj[4] or enhance_audio(proj[3], pid)  # Reuses or enhances.
        update_project(pid, enhanced_path=enhanced)  # Updates.
        mp3, bench = clone_synthesize(enhanced, new_text_entry.get() or "Test", pid, new_emotion_combo.get())  # Synthesizes.
        update_project(pid, output_mp3=mp3, notes=new_notes_entry.get())  # Updates.
        messagebox.showinfo("Success", f"Updated!{bench}")  # Success popup.
    except ValueError as e:
        messagebox.showerror("Error", str(e))  # Error popup.

ttk.Button(hist_tab, text="Edit", command=edit_tk).pack()  # Button.

root.mainloop()  # Starts UI.