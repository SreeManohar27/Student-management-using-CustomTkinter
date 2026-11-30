import json
import customtkinter as ctk

FILE = "students.json"
students = {}

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

# Classes (inheritance and polymorphism)
class Student:
    def __init__(self, sid, name, age, course):
        self.sid = sid
        self.name = name
        self.age = age
        self.course = course

    def info(self):
        return self.sid + "  " + self.name + "  " + str(self.age) + "  " + self.course

class Undergrad(Student):
    def __init__(self, sid, name, age, course, year):
        super().__init__(sid, name, age, course)
        self.year = year

    def info(self):
        return super().info() + "  Year " + self.year

class Postgrad(Student):
    def __init__(self, sid, name, age, course, topic):
        super().__init__(sid, name, age, course)
        self.topic = topic

    def info(self):
        return super().info() + "  " + self.topic

def save():
    out = []
    for s in students.values():
        d = {"id": s.sid, "name": s.name, "age": s.age, "course": s.course}
        if type(s) == Undergrad:
            d["t"] = "UG"
            d["year"] = s.year
        else:
            d["t"] = "PG"
            d["topic"] = s.topic
        out.append(d)
    with open(FILE, "w") as f:
        json.dump(out, f)

def load():
    try:
        with open(FILE) as f:
            data = json.load(f)
        for r_ in data:
            if r_["t"] == "UG":
                students[r_["id"]] = Undergrad(r_["id"], r_["name"], r_["age"], r_["course"], r_["year"])
            else:
                students[r_["id"]] = Postgrad(r_["id"], r_["name"], r_["age"], r_["course"], r_["topic"])
    except Exception:
        pass

def show_error(msg):
    win = ctk.CTkToplevel(root)
    win.title("Error")
    win.geometry("340x160")
    win.resizable(False, False)
    ctk.CTkLabel(win, text="Error!!!\n" + msg, wraplength=290,
                 font=ctk.CTkFont("Comic Sans", 13, "bold")).pack(padx=20, pady=(26, 10), expand=True)
    ctk.CTkButton(win, text="OK", width=90, corner_radius=20,
                command=win.destroy).pack(pady=(0, 18))
    win.after(100, win.grab_set)

def show(items=None):
    for w in lf.winfo_children():
        w.destroy()
    if items is None:
        items = students.values()
    kind = type_filter.get()
    if kind != "All":
        items = [s for s in items if (type(s) == Undergrad) == (kind == "UG")]
    items = list(items)
    count_label.configure(text="Students (" + str(len(items)) + ")")
    if not items:
        ctk.CTkLabel(lf, text="No students to show").pack(pady=24)
    for s in items:
        ctk.CTkButton(lf, text=s.info(), anchor="w",
                      border_width=2, corner_radius=10,
                      height=38, font=ctk.CTkFont("Consolas", 12),
                      command=lambda sid=s.sid: pick(sid)).pack(fill="x", pady=4, padx=4)

def reset_view():
    e_search.delete(0, "end")
    type_filter.set("All")
    show()
    
def clear():
    e_id.delete(0, "end")
    e_name.delete(0, "end")
    e_age.delete(0, "end")
    e_course.delete(0, "end")
    e_extra.delete(0, "end")
    r.set("")
    change_type()

def change_type():
    if r.get() == "":
        extra_label.grid_remove()
        e_extra.grid_remove()
    else:
        extra_label.configure(text="Year" if r.get() == "UG" else "Topic")
        extra_label.grid()
        e_extra.grid()

def validate_form(must_exist=None):
    if r.get() == "":
        raise ValueError("Select UG or PG first")
    sid = e_id.get()
    if sid == "" or e_name.get() == "" or e_course.get() == "" or e_extra.get() == "":
        raise ValueError("Please fill all fields")
    try:
        age = int(e_age.get())
    except ValueError:
        raise ValueError("Age must be a number")
    if age < 1 or age > 100:
        raise ValueError("Age must be between 1 and 120")
    if must_exist is False and sid in students:
        raise ValueError("ID already exists")
    if must_exist is True and sid not in students:
        raise ValueError("Student not found")
    return sid, age

def build_student(sid, age):
    if r.get() == "UG":
        return Undergrad(sid, e_name.get(), age, e_course.get(), e_extra.get())
    return Postgrad(sid, e_name.get(), age, e_course.get(), e_extra.get())

def add():
    try:
        sid, age = validate_form(must_exist=False)
        students[sid] = build_student(sid, age)
        save()
        reset_view()
        clear()
    except ValueError as e:
        show_error(str(e))

def update():
    try:
        sid, age = validate_form(must_exist=True)
        students[sid] = build_student(sid, age)
        save()
        reset_view()
        clear()
    except ValueError as e:
        show_error(str(e))

def delete():
    try:
        sid = e_id.get()
        if sid == "":
            raise ValueError("Enter a student ID first")
        if sid not in students:
            raise ValueError("Student not found")
        del students[sid]
        save()
        reset_view()
        clear()
    except ValueError as e:
        show_error(str(e))

def search():
    keyword = e_search.get().lower()
    show([s for s in students.values()
          if keyword in s.sid.lower() or keyword in s.name.lower()])

def pick(sid):
    if sid in students:
        s = students[sid]
        clear()
        e_id.insert(0, s.sid)
        e_name.insert(0, s.name)
        e_age.insert(0, str(s.age))
        e_course.insert(0, s.course)
        if type(s) == Undergrad:
            r.set("UG")
            change_type()
            e_extra.insert(0, s.year)
        else:
            r.set("PG")
            change_type()
            e_extra.insert(0, s.topic)

# GUI APPLICATION
root = ctk.CTk()
root.title("Student Management System" )
root.geometry("900x600")
root.minsize(820, 540)
root.configure()

header = ctk.CTkFrame(root, corner_radius=0, height=64)
header.pack(fill="x")
header.pack_propagate(False)
ctk.CTkLabel(header, text=" Student Management System", text_color="red",
             font=ctk.CTkFont("Segoe UI", 22, "bold")).pack(side="left", padx=24)

body = ctk.CTkFrame(root, fg_color="transparent")
body.pack(fill="both", expand=True, padx=16, pady=16)
body.grid_columnconfigure(0, weight=0)
body.grid_columnconfigure(1, weight=1)
body.grid_rowconfigure(0, weight=1)

fm = ctk.CTkFrame(body,corner_radius=16, width=330)
fm.grid(row=0, column=0, sticky="ns", padx=(0, 16))
fm.grid_propagate(False)
fm.grid_columnconfigure(0, weight=1)
fm.grid_columnconfigure(1, weight=1)

ctk.CTkLabel(fm, text="Student Details",
             font=ctk.CTkFont("Times New Roman", 16, "bold")).grid(
    row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 6))

r = ctk.StringVar(value="")
ctk.CTkLabel(fm, text="Type",).grid(
    row=1, column=0, columnspan=2, sticky="w", padx=18)
ctk.CTkRadioButton(fm, text="Undergrad (UG)", variable=r, value="UG", command=change_type,).grid(
    row=2, column=0, sticky="w", padx=(18, 4), pady=(2, 8))
ctk.CTkRadioButton(fm, text="Postgrad (PG)", variable=r, value="PG", command=change_type).grid(
    row=2, column=1, sticky="w", padx=4, pady=(2, 8))

def field(row, label):
    ctk.CTkLabel(fm, text=label).grid(
        row=row, column=0, columnspan=2, sticky="w", padx=18, pady=(4, 0))
    e = ctk.CTkEntry(fm, corner_radius=8, height=32, border_color="white")
    e.grid(row=row + 1, column=0, columnspan=2, sticky="we", padx=18, pady=(0, 2))
    return e

e_id = field(3, "ID")
e_name = field(5, "Name")
e_age = field(7, "Age")
e_course = field(9, "Course")

extra_label = ctk.CTkLabel(fm, text="Year")
extra_label.grid(row=11, column=0, columnspan=2, sticky="w", padx=18, pady=(4, 0))
e_extra = ctk.CTkEntry(fm, corner_radius=8, height=32, border_color="white")
e_extra.grid(row=12, column=0, columnspan=2, sticky="we", padx=18, pady=(0, 2))

bf = ctk.CTkFrame(fm, fg_color="transparent")
bf.grid(row=13, column=0, columnspan=2, sticky="we", padx=14, pady=(14, 16))
bf.grid_columnconfigure(0, weight=1)
bf.grid_columnconfigure(1, weight=1)
ctk.CTkButton(bf, text="Add", corner_radius=20, command=add).grid(row=0, column=0, padx=4, pady=4, sticky="we")
ctk.CTkButton(bf, text="Update", corner_radius=20, command=update,
              fg_color="Blue", hover_color="gray").grid(row=0, column=1, padx=4, pady=4, sticky="we")
ctk.CTkButton(bf, text="Delete", corner_radius=20, command=delete,
              fg_color="red", hover_color="gray").grid(row=1, column=0, padx=4, pady=4, sticky="we")
ctk.CTkButton(bf, text="Clear", corner_radius=20, command=clear,
              fg_color="gray", hover_color="gray").grid(row=1, column=1, padx=4, pady=4, sticky="we")

right = ctk.CTkFrame(body, corner_radius=16)
right.grid(row=0, column=1, sticky="nsew")

sf = ctk.CTkFrame(right, fg_color="transparent")
sf.pack(fill="x", padx=16, pady=(16, 6))
count_label = ctk.CTkLabel(sf, text="Students",
                           font=ctk.CTkFont("Arial", 16, "bold"))
count_label.pack(side="left")
ctk.CTkButton(sf, text="Go", width=60, corner_radius=20, command=search).pack(side="right")
e_search = ctk.CTkEntry(sf, width=220, corner_radius=20, border_color="White",
                        placeholder_text="🔍  Search by ID or name")
e_search.pack(side="right", padx=8)
type_filter = ctk.CTkComboBox(sf, values=["All", "UG", "PG"], width=80, state="readonly",
                              corner_radius=20, border_color="Blue",
                              command=lambda v: search())
type_filter.set("All")
type_filter.pack(side="right", padx=(0, 4))

lf = ctk.CTkScrollableFrame(right, corner_radius=12)
lf.pack(padx=16, pady=(6, 16), fill="both", expand=True)

change_type()
load()
show()
root.mainloop()