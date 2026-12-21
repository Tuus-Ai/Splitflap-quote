import tkinter as tk
r = tk.Tk()
r.attributes("-fullscreen", True)
r.configure(bg="black")
tk.Label(r, text="", bg="black").pack()
r.mainloop()
